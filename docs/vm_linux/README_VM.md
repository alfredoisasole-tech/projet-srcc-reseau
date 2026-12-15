# VM Linux – Intranet HTTPS (test J3-T6)

## La machine

| Élément | Valeur |
|---|---|
| Nom VirtualBox | `CEP-VM-Intranet` (Debian 13 « trixie », 64 bits) |
| Ressources | 1 vCPU, 1024 Mo de RAM, disque VDI de 10 Go |
| Nom d'hôte | `srv-intranet.cep.local` |
| Langue / fuseau | fr_FR, clavier fr, Africa/Douala |
| Comptes | utilisateur `cep` / `cep123` ; `root` / `cep123` |
| Réseau | NAT VirtualBox avec redirections de ports vers l'hôte Windows |

| Sur l'hôte Windows | Dans la VM |
|---|---|
| 127.0.0.1:2222 | 22 (SSH) |
| 127.0.0.1:8080 | 80 (HTTP → redirection 301) |
| 127.0.0.1:8443 | 443 (HTTPS) |

Connexion SSH depuis Windows (clé déposée à l'installation, pas de mot de passe à taper) :

```powershell
ssh -i "C:\Users\user\VirtualBox VMs\CEP-VM-Intranet-cle\cep_vm_ed25519" -p 2222 root@127.0.0.1
```

Démarrer la VM sans fenêtre, puis l'arrêter proprement :

```powershell
& "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe" startvm CEP-VM-Intranet --type headless
```

```powershell
& "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe" controlvm CEP-VM-Intranet acpipowerbutton
```

Pour la soutenance, on peut aussi l'ouvrir normalement dans VirtualBox et se connecter en `root` / `cep123`.

## Installation

1. Debian installé automatiquement (`VBoxManage unattended install` + preseed personnalisé) :
   apache2, openssl, tshark, curl et openssh-server sont installés d'office.
2. [01_installer_intranet_https.sh](01_installer_intranet_https.sh), repris du guide Jour 3 :
   - `/etc/hosts` : `127.0.0.1 intranet.cep.local` ;
   - page `/var/www/intranet.cep.local/index.html` (session « CEP-FIN-2026 ») ;
   - clé RSA 2048 + certificat X.509 auto-signé 365 jours, SAN `DNS:intranet.cep.local`,
     sujet `C=CM, ST=Centre, L=Yaounde, O=Cam-Epargne Plus, OU=DSI, CN=intranet.cep.local` ;
   - VirtualHost :80 → `Redirect permanent` vers https, VirtualHost :443 avec `SSLEngine on`,
     `Options -Indexes +FollowSymLinks` ;
   - `a2enmod ssl rewrite`, `a2ensite intranet.cep.local.conf`, `a2dissite 000-default.conf`,
     `apache2ctl configtest` (Syntax OK), redémarrage d'Apache.
3. [02_test_J3-T6.sh](02_test_J3-T6.sh) : le test ci-dessous.

## Test J3-T6 – HTTP en clair contre HTTPS chiffré (15/12/2026) : RÉUSSI

Méthode : capture tshark sur `lo` (ports 80 et 443) ; la redirection du port 80 est
remplacée un instant par le site lui-même, pour obtenir la même page en HTTP et en HTTPS ;
puis la redirection est rétablie.

| Constat | Preuve |
|---|---|
| En HTTP, la requête `GET /` et la réponse `200` sont lisibles, ainsi que tout le HTML, y compris « CEP-FIN-2026 » | `preuves/rapport_J3-T6.txt` |
| En HTTPS, seuls le ClientHello et le ServerHello sont visibles ; TLS 1.3, suite `TLS_AES_256_GCM_SHA384` | `preuves/tls_version.txt` |
| Les données applicatives HTTPS ne sont que des octets chiffrés ; « CEP-FIN-2026 » apparaît 0 fois dans le flux 443 | `preuves/rapport_J3-T6.txt` |
| Les deux pages reçues sont identiques (721 octets) : seul le transport change | `page_http.html`, `page_https.html` |
| Après restauration, `curl -I http://intranet.cep.local` → `301 Moved Permanently`, `Location: https://intranet.cep.local/` | `preuves/redirection_apres_restauration.txt` |

En TLS 1.3, le certificat lui-même est envoyé chiffré : il n'apparaît pas en clair dans la capture,
contrairement à TLS 1.2.

La capture complète `preuves/capture_http_https.pcapng` s'ouvre dans Wireshark :
filtre `http` (contenu lisible), puis `tls` (contenu chiffré) ; clic droit > Suivre > Flux TCP.

## Problèmes rencontrés

- Le nom d'hôte reçu à l'installation était « 10 » (DHCP du NAT) : remis à `srv-intranet` avec `hostnamectl`.
- La première version du script croyait l'entrée `intranet.cep.local` présente dans `/etc/hosts`
  parce que `srv-intranet.cep.local` contient ce texte : le contrôle est maintenant exact.
- Le serveur SSH ne répondait pas pendant les premières minutes après le redémarrage (connexion réinitialisée) ;
  il a répondu ensuite sans intervention.
