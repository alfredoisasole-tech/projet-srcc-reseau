#!/bin/bash
# Projet CEP - Test J3-T6 : meme page en HTTP puis en HTTPS, capture tshark sur lo, puis restauration.
# A executer en root apres 01_installer_intranet_https.sh. Resultats dans /root/j3t6/.
set -e
OUT=/root/j3t6; mkdir -p $OUT; cd $OUT
CONF=/etc/apache2/sites-available/intranet.cep.local.conf
CRT=/etc/ssl/cep/intranet.cep.local.crt

# 1. Debut de la capture sur la boucle locale
rm -f capture_http_https.pcapng
tshark -i lo -f "tcp port 80 or tcp port 443" -w capture_http_https.pcapng -q &
TS=$!; sleep 3

# 2. Sur :80, remplacer temporairement Redirect par DocumentRoot
cp $CONF $CONF.bak
sed -i 's#    Redirect permanent / https://intranet.cep.local/#    DocumentRoot /var/www/intranet.cep.local#' $CONF
systemctl reload apache2; sleep 1

# 3. Meme page en HTTP puis en HTTPS
curl -s http://intranet.cep.local/ > page_http.html
curl -s --cacert $CRT https://intranet.cep.local/ > page_https.html
sleep 2; kill -INT $TS; wait $TS 2>/dev/null || true

# 4. Retablir la redirection et verifier
cp $CONF.bak $CONF; systemctl reload apache2; sleep 1
curl -sI http://intranet.cep.local/ > redirection_apres_restauration.txt

# 5. Analyse de la capture
{
echo "=== Paquets captures ==="; tshark -r capture_http_https.pcapng | wc -l
echo; echo "=== HTTP (port 80) : requete et reponse en clair ==="
tshark -r capture_http_https.pcapng -Y http -T fields -e frame.number -e ip.src -e ip.dst -e http.request.method -e http.request.uri -e http.response.code
echo; echo "=== HTTP : corps lisible (extrait) ==="
tshark -r capture_http_https.pcapng -q -z follow,tcp,ascii,0 | grep -m3 -E "CEP-FIN-2026|<title>|Cam-Epargne"
echo; echo "=== HTTPS (port 443) : poignee de main TLS ==="
tshark -r capture_http_https.pcapng -Y "tls.handshake.type" -T fields -e frame.number -e ip.src -e ip.dst -e tls.handshake.type -e tls.record.version
echo "(1 = ClientHello, 2 = ServerHello, 11 = Certificate, 16 = ClientKeyExchange)"
echo; echo "=== HTTPS : donnees applicatives chiffrees ==="
tshark -r capture_http_https.pcapng -Y "tls.app_data" -T fields -e frame.number -e tls.record.content_type -e tls.app_data | cut -c1-90
echo; echo "=== Recherche du texte CEP-FIN-2026 dans le flux HTTPS (doit etre vide) ==="
tshark -r capture_http_https.pcapng -q -z follow,tcp,ascii,1 | grep -c "CEP-FIN-2026" || true
echo; echo "=== Redirection apres restauration (curl -I http) ==="; cat redirection_apres_restauration.txt
} > rapport_J3-T6.txt 2>&1
cat rapport_J3-T6.txt
