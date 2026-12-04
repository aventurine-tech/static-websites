#!/bin/bash
# Serves one site of this repository from this server, on its own domain.
#
#   bash host_site.sh pelete.md           # step 1: put the site on the server, safe before DNS is changed.
#                                         #         HTTPS works at once with a temporary self-signed certificate,
#                                         #         which is enough behind Cloudflare in "Full" or "Flexible" mode.
#   bash host_site.sh pelete.md --tls     # step 2: after DNS points here, get the Let's Encrypt certificate
#   bash host_site.sh pelete.md --remove  # take the site off this server again
#
# Run it again at any time: it pulls the newest files and re-installs the nginx config.
# It touches only:
#   /opt/static-websites                              a clone of this repository (branch dev)
#   /etc/nginx/sites-available/static-<domain>.conf   and its link in sites-enabled
#   /etc/nginx/snippets/static-site-<domain>.conf
#   /etc/nginx/ssl/static-<domain>/                   the temporary certificate
#   /etc/letsencrypt                                  (only with --tls, one new certificate)
#   /etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh   reloads nginx after any certificate renewal
# The Django sites and their nginx files are not changed. If nginx rejects the new
# config, the previous files are put back and nginx is not reloaded.
set -euo pipefail

REPO_URL="${REPO_URL:-https://github.com/aventurine-tech/static-websites.git}"
BRANCH="${BRANCH:-dev}"
CLONE="${CLONE:-/opt/static-websites}"
NGINX="${NGINX_DIR:-/etc/nginx}"
LE="${LE_DIR:-/etc/letsencrypt}"
WEBROOT=/var/www/certbot

DOMAIN="${1:-}"
MODE="${2:-}"
case "$DOMAIN" in
  ""|-*|*/*|*..*) echo "Usage: bash host_site.sh <domain> [--tls|--remove]"; exit 1;;
esac
case "$MODE" in ""|--tls|--remove) ;; *) echo "Unknown option $MODE"; exit 1;; esac

AVAIL="$NGINX/sites-available/static-$DOMAIN.conf"
ENABLED="$NGINX/sites-enabled/static-$DOMAIN.conf"
SNIPPET="$NGINX/snippets/static-site-$DOMAIN.conf"

reload_nginx() { if [ -n "${NO_RELOAD:-}" ]; then echo "(reload skipped)"; else systemctl reload nginx; fi; }

if [ "$MODE" = "--remove" ]; then
  rm -f "$ENABLED" "$AVAIL" "$SNIPPET"
  rm -rf "$NGINX/ssl/static-$DOMAIN"
  nginx -t 2>&1 | tail -n 2
  reload_nginx
  echo "$DOMAIN is no longer served from this server. The clone in $CLONE and any certificate were left in place."
  exit 0
fi

# Refuse a domain that another nginx file on this server already answers for.
OTHER="$(grep -rlE "server_name[^;]*[[:space:]](www\.)?${DOMAIN//./\\.}[[:space:];]" "$NGINX/sites-enabled" "$NGINX/conf.d" 2>/dev/null | grep -v "static-$DOMAIN.conf" || true)"
if [ -n "$OTHER" ]; then
  echo "ERROR: $DOMAIN is already named in: $OTHER"; echo "Nothing was changed."; exit 1
fi

# 1. Files
if [ -d "$CLONE/.git" ]; then
  git -C "$CLONE" fetch --quiet origin "$BRANCH"
  git -C "$CLONE" checkout --quiet "$BRANCH"
  BEFORE="$(git -C "$CLONE" rev-parse HEAD)"
  git -C "$CLONE" merge --quiet --ff-only "origin/$BRANCH"
  # the pull may have brought a newer version of this script: start again with it
  if [ "$BEFORE" != "$(git -C "$CLONE" rev-parse HEAD)" ] && [ -z "${HOST_SITE_RESTARTED:-}" ]; then
    HOST_SITE_RESTARTED=1 exec bash "$CLONE/deploy/host_site.sh" "$@"
  fi
else
  git clone --quiet --branch "$BRANCH" "$REPO_URL" "$CLONE"
fi
chmod -R a+rX "$CLONE"
ROOT="$CLONE/$DOMAIN"
[ -f "$ROOT/index.html" ] || { echo "ERROR: $ROOT/index.html not found. Is '$DOMAIN' a folder of the repository?"; exit 1; }
echo "Files: $ROOT at commit $(git -C "$CLONE" log -1 --format='%h %s')"

# 2. Certificate (only when asked)
CERT="$LE/live/$DOMAIN/fullchain.pem"
if [ "$MODE" = "--tls" ] && [ ! -f "$CERT" ]; then
  [ -f "$ENABLED" ] || { echo "ERROR: run step 1 first: bash host_site.sh $DOMAIN"; exit 1; }
  if ! grep -q acme-challenge "$AVAIL" 2>/dev/null; then echo "ERROR: run step 1 again first: bash host_site.sh $DOMAIN"; exit 1; fi
  mkdir -p "$WEBROOT"
  certbot certonly --webroot -w "$WEBROOT" -d "$DOMAIN" -d "www.$DOMAIN" --non-interactive --agree-tos --keep-until-expiring \
    || { echo; echo "ERROR: no certificate. Check that $DOMAIN and www.$DOMAIN both point to this server, then run this again."; echo "The site keeps working as before, with the temporary certificate."; exit 1; }
fi

# A renewed certificate is only used after nginx reloads: make sure that happens.
HOOK="$LE/renewal-hooks/deploy/reload-nginx.sh"
if [ -d "$LE" ] && [ ! -f "$HOOK" ]; then
  mkdir -p "$(dirname "$HOOK")"
  printf '#!/bin/sh\n# Runs after certbot renews a certificate (installed by static-websites deploy/host_site.sh).\nnginx -t && systemctl reload nginx\n' > "$HOOK"
  chmod 755 "$HOOK"
  echo "Installed $HOOK"
fi

# 3. nginx config, with a way back if nginx does not accept it
if [ -f "$CERT" ]; then
  CERT_DIR="$LE/live/$DOMAIN"
else
  CERT_DIR="$NGINX/ssl/static-$DOMAIN"
  if [ ! -f "$CERT_DIR/fullchain.pem" ]; then
    mkdir -p "$CERT_DIR"; chmod 700 "$CERT_DIR"
    openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj "/CN=$DOMAIN" \
      -addext "subjectAltName=DNS:$DOMAIN,DNS:www.$DOMAIN" \
      -keyout "$CERT_DIR/privkey.pem" -out "$CERT_DIR/fullchain.pem" 2>/dev/null
    chmod 600 "$CERT_DIR/privkey.pem"
  fi
fi
HERE="$CLONE/deploy/nginx"
BAK="$(mktemp -d)"
for f in "$AVAIL" "$SNIPPET"; do [ -f "$f" ] && cp -p "$f" "$BAK/"; done
HAD_LINK=0; [ -L "$ENABLED" ] && HAD_LINK=1

mkdir -p "$NGINX/snippets" "$NGINX/sites-available" "$NGINX/sites-enabled"
sed -e "s|__DOMAIN__|$DOMAIN|g" -e "s|__ROOT__|$ROOT|g" "$HERE/static-site-files.conf.template" > "$SNIPPET"
# rules that only this site has (old addresses, its own 404 page), if any
if [ -f "$HERE/sites/$DOMAIN.conf" ]; then { echo; cat "$HERE/sites/$DOMAIN.conf"; } >> "$SNIPPET"; fi
sed -e "s|__DOMAIN__|$DOMAIN|g" -e "s|__ROOT__|$ROOT|g" -e "s|__CERT_DIR__|$CERT_DIR|g" \
    "$HERE/static-site.conf.template" > "$AVAIL"
ln -sfn "$AVAIL" "$ENABLED"

if ! nginx -t 2>"$BAK/nginx.log"; then
  cat "$BAK/nginx.log"
  rm -f "$AVAIL" "$SNIPPET"
  for f in "$BAK"/*.conf; do
    [ -f "$f" ] || continue
    case "$(basename "$f")" in static-site-*) cp -p "$f" "$SNIPPET";; *) cp -p "$f" "$AVAIL";; esac
  done
  [ "$HAD_LINK" = 1 ] || rm -f "$ENABLED"
  echo "ERROR: nginx rejected the config. The previous files were put back and nginx was not reloaded."
  exit 1
fi
reload_nginx
rm -rf "$BAK"

# 4. Check, asking this server directly (works before DNS is changed)
check() { # url [extra curl options]
  local url="$1"; shift
  curl -s -k --noproxy '*' -o /tmp/host_site_body -w '%{http_code}' --resolve "$DOMAIN:80:127.0.0.1" --resolve "$DOMAIN:443:127.0.0.1" "$@" "$url" || true
}
if [ -z "${NO_RELOAD:-}" ]; then
  sleep 2   # give nginx a moment to switch to the new config
  CODE="$(check "https://$DOMAIN/")"
  echo "Local check: https://$DOMAIN/ answers HTTP $CODE"
  if grep -qi 'name="robots" content="noindex' /tmp/host_site_body 2>/dev/null; then
    echo "WARNING: the home page still carries a noindex tag, search engines will skip it."
  fi
  echo "Local check: http://$DOMAIN/ as passed on by Cloudflare answers HTTP $(check "http://$DOMAIN/" -H 'X-Forwarded-Proto: https')"
  rm -f /tmp/host_site_body
fi

MYIP="$(hostname -I 2>/dev/null | awk '{print $1}')"
DNSIP="$(getent ahostsv4 "$DOMAIN" 2>/dev/null | awk 'NR==1{print $1}')"
echo "DNS: $DOMAIN points to ${DNSIP:-nothing}; this server is ${MYIP:-unknown}."
if [ -f "$CERT" ]; then
  echo "Done: $DOMAIN is served from this server with its Let's Encrypt certificate."
else
  echo "Ready, with a temporary certificate. Next: point $DOMAIN and www.$DOMAIN to this server, then run:"
  echo "  bash $CLONE/deploy/host_site.sh $DOMAIN --tls"
fi
