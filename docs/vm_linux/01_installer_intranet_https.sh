#!/bin/bash
# Projet CEP - VM Linux (Debian 13) : intranet.cep.local en HTTPS (Apache2 + OpenSSL)
# Repris du guide Jour 3 du groupe. A executer en root : bash 01_installer_intranet_https.sh
set -e

# 1. Paquets (deja pre-installes par l'installation automatique, relance sans risque)
apt-get update -q
DEBIAN_FRONTEND=noninteractive apt-get install -y -q apache2 openssl tshark curl

# 2. Resolution locale (la VM n'est pas reliee au DNS Packet Tracer)
grep -qE "[[:space:]]intranet\.cep\.local([[:space:]]|$)" /etc/hosts || echo "127.0.0.1   intranet.cep.local" >> /etc/hosts

# 3. Page d'accueil de l'intranet
mkdir -p /var/www/intranet.cep.local
cat > /var/www/intranet.cep.local/index.html << 'EOF'
<!DOCTYPE html>
<html lang="fr">
<head><meta charset="UTF-8"><title>Intranet Securise - Microfinance CEP</title></head>
<body style="font-family: Arial, sans-serif; background:#f1f5f9; padding:40px;">
  <div style="max-width:700px; margin:auto; background:white; padding:30px; border-radius:8px; border-top:6px solid #1b365d;">
    <h1 style="color:#1b365d;">Microfinance Cam-Epargne Plus (CEP)</h1>
    <h3 style="color:#0d9488;">Portail Intranet Financier Securise (HTTPS / TLS)</h3>
    <p>Bienvenue sur l'espace interne chiffre de CEP. Identifiant session : <strong>CEP-FIN-2026</strong>.</p>
    <p><em>Document de demonstration pour analyse protocolaire HTTP vs HTTPS (Wireshark).</em></p>
  </div>
</body>
</html>
EOF
chown -R www-data:www-data /var/www/intranet.cep.local

# 4. Cle privee RSA 2048 bits et certificat X.509 auto-signe (365 jours)
mkdir -p /etc/ssl/cep
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout /etc/ssl/cep/intranet.cep.local.key \
    -out /etc/ssl/cep/intranet.cep.local.crt \
    -addext "subjectAltName=DNS:intranet.cep.local" \
    -subj "/C=CM/ST=Centre/L=Yaounde/O=Cam-Epargne Plus/OU=DSI/CN=intranet.cep.local"
chmod 600 /etc/ssl/cep/intranet.cep.local.key

# 5. VirtualHosts : redirection HTTP (80) -> HTTPS (443)
cat > /etc/apache2/sites-available/intranet.cep.local.conf << 'EOF'
<VirtualHost *:80>
    ServerName intranet.cep.local
    Redirect permanent / https://intranet.cep.local/
</VirtualHost>
<VirtualHost *:443>
    ServerName intranet.cep.local
    DocumentRoot /var/www/intranet.cep.local
    SSLEngine on
    SSLCertificateFile /etc/ssl/cep/intranet.cep.local.crt
    SSLCertificateKeyFile /etc/ssl/cep/intranet.cep.local.key
    <Directory /var/www/intranet.cep.local>
        Options -Indexes +FollowSymLinks
        AllowOverride None
        Require all granted
    </Directory>
</VirtualHost>
EOF

# 6. Modules SSL/Rewrite et activation du site
a2enmod ssl rewrite
a2ensite intranet.cep.local.conf
a2dissite 000-default.conf
apache2ctl configtest
systemctl restart apache2

# 7. Verifications
curl -sI http://intranet.cep.local
curl -s --cacert /etc/ssl/cep/intranet.cep.local.crt https://intranet.cep.local/ | head -5
openssl x509 -in /etc/ssl/cep/intranet.cep.local.crt -noout -subject -issuer -dates -ext subjectAltName
