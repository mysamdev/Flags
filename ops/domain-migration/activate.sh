#!/usr/bin/env bash
# Run as root on the existing Flags VPS after creating the DNS-only A record.
set -euo pipefail
cd "$(dirname "$0")"
domain=flags.masirad.ir
ip=51.75.84.211
site=/etc/nginx/sites-available/$domain
enabled=/etc/nginx/sites-enabled/$domain
test "$(id -u)" -eq 0
for ns in ashley.ns.cloudflare.com weston.ns.cloudflare.com; do
    test "$(dig @"$ns" +short "$domain" A)" = "$ip" || { echo "DNS not ready at $ns"; exit 1; }
    test -z "$(dig @"$ns" +short "$domain" AAAA)" || { echo "Review IPv6 before issuance"; exit 1; }
done
curl -fsS http://127.0.0.1:8195/health
test -f "$site" && test -L "$enabled"
certbot certonly --nginx --non-interactive --agree-tos --register-unsafely-without-email --keep-until-expiring -d "$domain"
backup=$(mktemp /tmp/flags-nginx.XXXXXX)
cp "$site" "$backup"
trap 'cp "$backup" "$site"; nginx -t && systemctl reload nginx; rm -f "$backup"' ERR
install -m 644 flags-https.conf "$site"
nginx -t
systemctl reload nginx
# Retry just the new HTTPS origin after reload; do not touch the apex until proven.
for i in $(seq 1 10); do
    if curl -fsS --noproxy '*' --resolve "$domain:443:$ip" "https://$domain/health"; then break; fi
    sleep 1
done
curl -fsS --noproxy '*' --resolve "$domain:443:$ip" "https://$domain/health"
expected=$(awk '{print $1; exit}' /var/www/flags-downloads/SHA256SUMS.txt)
actual=$(curl -fsS --noproxy '*' --resolve "$domain:443:$ip" "https://$domain/downloads/Flags-Android-1.0.0.apk" | sha256sum | awk '{print $1}')
test "$actual" = "$expected"
trap - ERR
rm -f "$backup"
echo "HTTPS and APK verified. Apex unchanged; review and apply redirect separately."
