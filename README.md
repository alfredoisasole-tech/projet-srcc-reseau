# SRCC – Projet « Couche haute et architecture réseau »

Réseau d'entreprise de la **SRCC** (Société de Recouvrement des Créances du Cameroun) conçu pour Dabare-Technology.
Projet universitaire ULC-Icam (Faculté d'Ingénierie, X2), simulé dans **Cisco Packet Tracer 9.0** puis déployé sur des **machines virtuelles** (VirtualBox).

## 1. Ce que demande le projet

| Site | Utilisateurs | Besoin principal |
|---|---|---|
| Direction Générale – Yaoundé | ~50 | Adressage sans gaspillage, messagerie sécurisée centralisée (`mail.srcc.cm`, webmail) |
| Direction Commerciale – Douala | 100 | Site vitrine (domaine `.local`, CMS WordPress), Wi-Fi |
| DRI – Yagoua | 15 | Redondance de l'accès / des liaisons |
| Centre de collecte – Ebolowa | 30 | Téléphonie IP (IPBX Asterisk/FreePBX, softphones) |
| DAMR et DAJ – Kribi | ~40 | Accès **uniquement** au serveur de messagerie de la DG |

Les sites sont interconnectés par un protocole de routage dynamique justifié (**OSPF** retenu).
Livrables : rapport détaillé, archive des configurations (Packet Tracer + serveur mail), PowerPoint (20 diapos max), soutenance.

## 2. Architecture réalisée

- **Plan d'adressage** : bloc unique `172.16.0.0/23` découpé en **VLSM** (un sous-réseau par besoin réel, liaisons routeur-routeur en /30, réserve pour l'extension).
- **Routage** : OSPF processus 1, zone 0, interfaces LAN en `passive-interface`, coût série 64 / Gigabit 1.
- **Redondance** : Yagoua est reliée à Yaoundé (coût 65) **et** à Douala (secours, coût 129). Test de panne validé (bascule automatique).
- **Sécurité** : ACL étendue nommée `KRIBI-VERS-DG` sur R-KRB. DAMR et DAJ ne joignent que le serveur de la DG (DNS, SMTP, POP3, HTTP/HTTPS, ping) et sont isolés l'un de l'autre.
- **Services** : DNS + messagerie + webmail (SRV-DG), site vitrine `www.srcc.local` (SRV-WEB), DHCP + Wi-Fi WPA2 à Douala.
- **ToIP Ebolowa** : VLAN 10 données / VLAN 20 voix, router-on-a-stick, Call Manager Express (R-EBO, Cisco 2811), DHCP option 150, téléphones 1001/1002 enregistrés et appel établi.

### Équipements Packet Tracer

Routeurs Cisco 2911 (R-YDE, R-DLA, R-YGA, R-KRB) + 2811 pour R-EBO (seul modèle acceptant `telephony-service` dans cette version), switchs 2960-24TT, serveurs, PC, point d'accès et portable Wi-Fi. Liaisons WAN en série (lignes louées).

## 3. Contenu du dépôt

| Fichier / dossier | Rôle |
|---|---|
| `SRCC_Topologie.pkt` | Topologie complète Packet Tracer, configurée et testée |
| `02 Configurations equipements.txt` | Plan d'adressage et configuration de chaque équipement, tests réalisés |
| `SRCC_Builder.pts` | Module de script Packet Tracer qui construit/configure la topologie (menu *Extensions*) |
| `site_web/` | Pages du site vitrine (accueil, services, contact) |
| `01 Identifiants.txt` | Identifiants de **laboratoire** (non versionné, voir `.gitignore`) |

## 4. Comment rouvrir le projet

1. Installer Cisco Packet Tracer 9.0 et ouvrir `SRCC_Topologie.pkt`.
2. Les routeurs/commutateurs utilisent le compte de labo décrit dans `01 Identifiants.txt` (à demander à l'équipe).
3. Pour reconstruire depuis zéro : *Extensions → Scripting → Import module* `SRCC_Builder.pts`, puis lancer les entrées « SRCC - 1 … 14 » dans l'ordre.

## 5. Déploiement sur machines virtuelles (en cours)

Trois PC, un serveur chacun, plus une VM cliente de test :

| VM | Rôle | IP prévue |
|---|---|---|
| VM-MAIL | Postfix, Dovecot, Roundcube, BIND (`mail.srcc.cm`) | 172.16.1.98 |
| VM-WEB | WordPress sur Apache/PHP/MySQL (`www.srcc.local`) | 172.16.1.114 |
| VM-IPBX | FreePBX / Asterisk | 172.16.1.121 |
| VM-CLIENT | Xubuntu : Thunderbird, Firefox, Zoiper (tests) | 172.16.1.150 |

Chaque VM : carte 1 en NAT (accès internet pour l'installation), carte 2 en accès par pont avec IP fixe dans `172.16.0.0/23`, sans passerelle.

## 6. Avancement

- [x] Topologie Packet Tracer, OSPF, redondance, ACL, DNS/mail, site web, Wi-Fi/DHCP, ToIP
- [ ] Test softphone (Cisco IP Communicator) sur PC-EBO1
- [ ] VM-MAIL, VM-WEB, VM-IPBX, VM-CLIENT
- [ ] Solution bonus
- [ ] Rapport (Visio, GanttProject, tableau comparatif, captures), PowerPoint, archive des configs

## 7. Équipe

Projet de groupe ULC-Icam – Alfredo Isasole Agamaka et coéquipiers.
