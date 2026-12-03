#!/bin/bash
# Puts a site draft on the preview address http://<server-ip>:8088/<folder>/
# Usage: bash static_preview.sh /root/<name>.zip
# Touches only /var/www/static-preview and /etc/nginx/conf.d/static-preview.conf.
set -euo pipefail

ZIP="${1:-/root/pelete.md-draft.zip}"
ROOT=/var/www/static-preview
CONF=/etc/nginx/conf.d/static-preview.conf
PORT=8088

[ -f "$ZIP" ] || { echo "ERROR: $ZIP not found"; exit 1; }
SITE="$(python3 -c 'import sys,zipfile; print(zipfile.ZipFile(sys.argv[1]).namelist()[0].split("/")[0])' "$ZIP")"
case "$SITE" in ""|.|..|*/*) echo "ERROR: unexpected zip layout"; exit 1;; esac

mkdir -p "$ROOT"
rm -rf "${ROOT:?}/$SITE"
python3 -m zipfile -e "$ZIP" "$ROOT"
chmod -R a+rX "$ROOT"

if [ ! -f "$CONF" ]; then
cat > "$CONF" <<NGINX
server {
    listen $PORT;
    listen [::]:$PORT;
    server_name _;
    root $ROOT;
    index index.html;
    add_header X-Robots-Tag "noindex, nofollow" always;
    location ~ /\. { deny all; }
}
NGINX
  if ! nginx -t 2>/tmp/static-preview-nginx.log; then
    cat /tmp/static-preview-nginx.log
    rm -f "$CONF"
    echo "ERROR: nginx rejected the preview config, it was removed again. Nothing else changed."
    exit 1
  fi
  systemctl reload nginx
fi

if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then
  ufw allow "$PORT"/tcp >/dev/null
  echo "Firewall: opened port $PORT"
fi

CODE="$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$PORT/$SITE/")"
IP="$(hostname -I | awk '{print $1}')"
echo "Local check: HTTP $CODE"
echo "Preview: http://$IP:$PORT/$SITE/"
