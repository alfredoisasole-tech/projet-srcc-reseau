# Journal des tâches — Projet CEP (configuration Packet Tracer)

Dernière mise à jour : 2026-12-17. Soutenance : 2026-12-18. Remise Moodle (devoir « DLA Livrable Projet couche haute ») : **jeudi 2026-12-17 à 23:58**.

## Identifiants de laboratoire (volontairement simples)

À utiliser uniquement dans cette maquette Packet Tracer. Ne jamais les réutiliser ailleurs.

| Usage | Valeur |
|---|---|
| Utilisateur SSH (privilège 15) | `admin_cep` |
| Mot de passe de l'utilisateur et `enable secret` (9 équipements) | `cep123` |
| Clé VPN principale (WAN 1, Siège ↔ Douala) | `cepvpn1` |
| Clé VPN de secours (WAN 5, bonus) | `cepvpn2` |
| Domaine | `cep.local` |

## Tâches réalisées

| # | Date | Tâche | Résultat |
|---|---|---|---|
| 1 | 2026-12-15 | Archivage de l'ancien projet SRCC : copie `Archive SRCC 2026-12-15.zip` (dans `Documents`), déplacement des fichiers dans `archive_SRCC/` | Fait. Commit `1bc7698`. Dépôt git conservé. |
| 2 | 2026-12-15 | Lecture des guides et livrables Jour 1 et Jour 2 (`Guide_Jour*_CEP.md`, `Livrable_Jour*_CEP.md`) | Fait |
| 3 | 2026-12-15 | Lecture du contexte Moodle : cours « Projet-couche haute » (sujet PDF 7 pages, devoirs KIN et DLA). Le PDF n'a pu être lu qu'en page de garde (affichage trop petit dans le volet) | Partiel : sujet complet à relire |
| 4 | 2026-12-15 | Lecture du guide et du livrable Jour 3 (SSH, ACL, DMZ, PAT, VPN, bonus, serveurs, VM Linux) dans `Téléchargements\CEP-Projet-Documents` | Fait |
| 5 | 2026-12-15 | Génération des 9 scripts IOS du Jour 1 + Jour 2 dans `configs/` (adressage, VLAN, trunks, ports access, SVI VLAN 99, sous-interfaces, `ip helper-address`) et de `guide.md` | Fait |
| 6 | 2026-12-15 | Vérification automatique de l'adressage : aucune IP en double, aucun chevauchement, chaque lien /30 cohérent aux deux bouts, 4 `ip helper-address`, `clock rate` seulement côté Siège | Fait, sans anomalie |
| 7 | 2026-12-15 | Extension des 9 scripts à la configuration complète : OSPF zone 0, route par défaut, ACL agences et DMZ, PAT, VPN IPsec WAN 1, bonus (WAN 5, routes flottantes AD 120, VPN de secours), SSH v2 | Fait |
| 8 | 2026-12-15 | Construction de la topologie dans Packet Tracer 9 (`CEP_Topologie.pkt`) : 19 équipements nommés, liens Ethernet, IP fixes des serveurs et de PC-ADMIN par script (`docs/pt_scripts/01_topologie.js`) ; 5 cartes HWIC-2T et 4 liens série posés à la main | Fait |
| 9 | 2026-12-15 | Application des configurations CLI par module de script PT (`getCommandLine().enterCommand()`), scripts `02` à `07` | Fait, après 3 corrections (voir « Problèmes rencontrés ») |
| 10 | 2026-12-15 | Licence `securityk9` activée sur R-SIEGE-YAOUNDE et R-DOUALA, `write memory` puis `reload`, puis renvoi de la configuration VPN | Fait (`show version` : securityk9 / Evaluation) |
| 11 | 2026-12-15 | Correctif ACL au Siège : les 3 lignes `deny … log` avaient été refusées (PT ne connaît pas `log`). Réinsérées sans `log` (séquences 155, 40 et 25) | Fait (`09_acl_export.js`) |
| 12 | 2026-12-15 | Serveurs (interface graphique) : 4 pools DHCP sur SRV-DHCP ; DNS ON + 4 enregistrements A sur SRV-DNS ; SMTP/POP3, domaine `cep.local` et 4 comptes sur SRV-MAIL ; page `index.html` du portail sur SRV-WEB-DMZ (HTTP et HTTPS ON) ; SRV-PUBLIC-FAI vérifié | Fait |
| 13 | 2026-12-15 | Les 4 PC passés en DHCP | Fait : voir « Résultats des tests » |
| 14 | 2026-12-15 | Export des 9 `running-config` réelles (onglet Config > Running Config > Export) dans `docs/running-config/` et des sorties `show` dans `docs/tests/` | Fait |
| 15 | 2026-12-15 | Tests J1 à J3 (voir ci-dessous) et enregistrement de `CEP_Topologie.pkt` | Fait (J3-T1 réalisé par l'utilisateur, J3-T5 par la bascule réelle de WAN 1) |
| 16 | 2026-12-15 | Schéma réseau généré par script (`docs/schema/generer_schema.py`) : `CEP_Schema_Reseau.vsdx` (Visio), `.pdf` et `.png`, A3 paysage, 19 équipements, IP, liens WAN, légende | Fait (rendu vérifié ; non ouvert dans Visio, absent du poste) |
| 17 | 2026-12-15 | VM VirtualBox `CEP-VM-Intranet` (Debian 13, installation automatique, SSH par clé) | Fait : voir `docs/vm_linux/README_VM.md` |
| 18 | 2026-12-15 | Intranet HTTPS sur la VM (`docs/vm_linux/01_installer_intranet_https.sh`) : Apache2, certificat OpenSSL auto-signé, redirection 80 → 443 | Fait (Syntax OK, 301 vers https) |
| 19 | 2026-12-15 | Test J3-T6 (`02_test_J3-T6.sh`), preuves dans `docs/vm_linux/preuves/` | Réussi |
| 20 | 2026-12-16 | Ajout de PC-DOUALA2, PC-BAFOUSSAM2, PC-GAROUA2 (le sujet exige au moins 2 PC par site), à la main dans Packet Tracer : PC-PT, port Fa0/2 du switch de l'agence (VLAN 10), DHCP. `01_topologie.js` mis à jour | Fait : 10.20.0.11, 10.20.1.11, 10.20.1.71 ; ping 4/4 de PC-DOUALA2 vers 200.100.50.10. Captures `J1_topologie_2PC_par_site.jpg`, `J2_PC-DOUALA2_DHCP_ping_FAI.jpg` |
| 21 | 2026-12-16 | Schéma Visio : 3 PC ajoutés, symbole pare-feu (ACL sur R-SIEGE-YAOUNDE) et zone « DMZ protégée » autour de SRV-WEB-DMZ | Fait |
| 22 | 2026-12-16 | Domaine mail de SRV-MAIL passé de `cep.local` à `cep.cm` (adresses `.local` refusées par le client mail PT), maquette enregistrée | Fait ; envoi SMTP/POP3 entre sites à réaliser par le groupe (saisie des mots de passe) |
| 23 | 2026-12-16 | Capture HTTP/HTTPS annotée par couche (`docs/vm_linux/annoter_capture.py` → `preuves/capture_annotee_HTTP_HTTPS.png`) | Fait |
| 24 | 2026-12-16 | Gantt réel (`docs/gestion_projet/Planning_Reel_CEP_6Etudiants.gan`) à partir du prévisionnel du groupe | Fait, à valider par la cheffe de projet |
| 25 | 2026-12-16 | Cahier de recette Word/PDF, 14 tests avec preuves (`docs/livrables/Cahier_de_recette_CEP.*`) | Fait : 13 OK, 1 à faire (messagerie) |
| 26 | 2026-12-16 | Rapport complété (gestion de projet, carte des services, ACL et flux, lecture par couche) et exporté en Word/PDF (`docs/livrables/Rapport_Projet_CEP.*`) ; ZIP de remise | Fait |
| 27 | 2026-12-17 | Test depuis PC-DOUALA1 : le trafic du VPN contournait `ACL_FILTER_AGENCES` (LAN du Siège et serveur mail joignables). Ajout de `ACL_LAN_OUT` (Gig0/0.10) et `ACL_SRV_OUT` (Gig0/0.20) en sortie | Corrigé et vérifié : pings refusés, DHCP et intranet OK. Capture `J3-T2_ACL_Douala_avant_apres.jpg` |
| 28 | 2026-12-17 | Nom de l’établissement mis à `ULC-ICAM` partout ; Gantt réel refait sur le nouveau prévisionnel ; rapport, cahier de recette, PowerPoint (15 diapositives) et ZIP regénérés | Fait ; dépôt Moodle à faire par le groupe |
| 29 | 2026-12-17 | Test de messagerie réalisé à la main : envoi `douala@cep.cm` → `garoua@cep.cm`, réception POP3 sur PC-GAROUA1 | Réussi ; recette 14/14. Captures `J3_mail_*.png` |

## Comptes de messagerie (SRV-MAIL, labo)

Domaine passé de `cep.local` à `cep.cm` le 16/12 : le client mail de Packet Tracer refuse les adresses en `.local`. Le DNS reste `cep.local`.

| Compte | Mot de passe |
|---|---|
| `siege@cep.cm` | `siege123` |
| `douala@cep.cm` | `douala123` |
| `bafoussam@cep.cm` | `bafoussam123` |
| `garoua@cep.cm` | `garoua123` |

## Résultats des tests

Preuves : sorties `show` dans `docs/tests/<équipement>.txt`, captures dans `docs/tests/captures/`.

| Test | Résultat |
|---|---|
| J1 – `show vlan brief`, `show interfaces trunk` (4 switchs) | OK : VLAN 10/20/30/99 au Siège, 10/99 en agence ; trunk Gi0/1 en 802.1q |
| J1 – SVI VLAN 99 | OK : 10.20.1.170, .178, .186, .194 up/up |
| J2 – Voisins OSPF | OK : R-SIEGE voit 2.2.2.2, 3.3.3.3, 4.4.4.4 en FULL |
| J2 – Route par défaut | OK : `O*E2 0.0.0.0/0` sur R-BAFOUSSAM et R-GAROUA |
| J2 – DHCP (relais `ip helper-address`) | OK : PC-SIEGE1 10.20.0.135, PC-DOUALA1 10.20.0.10 (le 16/12), PC-BAFOUSSAM1 10.20.1.10, PC-GAROUA1 10.20.1.70 ; 2e PC par agence : PC-DOUALA2 10.20.0.11, PC-BAFOUSSAM2 10.20.1.11, PC-GAROUA2 10.20.1.71 (passerelle et DNS 10.20.1.98 corrects) |
| J3-T2 – ACL agences | OK : intranet accessible depuis Douala et Garoua ; ping de PC-GAROUA1 vers PC-SIEGE1 refusé (« Destination host unreachable » renvoyé par 10.20.1.153, 4 correspondances sur la ligne `deny` 155) |
| J3-T3 – PAT | OK : page `http://200.100.50.10` affichée depuis Bafoussam ; `show ip nat translations` : 10.20.1.10:1025 → 10.20.1.157:1025 ; ping Garoua → 200.100.50.10 réussi |
| J3-T4 – VPN IPsec WAN 1 | OK : ISAKMP `QM_IDLE ACTIVE` des deux côtés ; IPsec esp-aes / esp-sha-hmac `ACTIVE`, 12 paquets encapsulés et 12 décapsulés sur R-DOUALA |
| DNS + DMZ | OK : `http://intranet.cep.local` ouvre le portail depuis Garoua et Douala |
| J3-T1 – SSH v2 | OK : `ssh -l admin_cep 10.20.1.169` depuis PC-ADMIN ouvre `R-SIEGE-YAOUNDE#` ; `telnet 10.20.1.169` est coupé aussitôt par le routeur, sans invite de connexion (`transport input ssh`). Captures `J3-T1_*` |
| J3-T5 – Bascule bonus | OK : S0/0/0 du Siège coupé → voisin OSPF 2.2.2.2 DOWN, routes `S [120/0] via 10.20.1.162` actives, intranet et page FAI toujours accessibles depuis Douala, ISAKMP de secours 10.20.1.161 ↔ .162 ACTIVE, PAT de Douala (10.20.0.11 → 10.20.1.157). Lien rétabli : OSPF FULL, routes flottantes retirées. Captures `J3-T5_*` |
| J3-T6 – VM Linux Apache2 HTTPS | OK : HTTP lisible (« CEP-FIN-2026 » en clair), HTTPS en TLS 1.3 chiffré (0 occurrence), redirection 301 rétablie. Voir `docs/vm_linux/` |

## Problèmes rencontrés et contournements

1. **Cartes HWIC-2T** : l'API de script (`addModuleAt`) échoue (« invalid vector subscript »). Cartes posées à la main, routeur éteint (eHWIC 0, et eHWIC 1 au Siège).
2. **Collage dans le CLI** : Packet Tracer ignore Ctrl+V dans le CLI. Configurations envoyées par module de script (`enterCommand`).
3. **Le « no » de fin de dialogue initial** : sur un switch (pas de dialogue) ou un routeur déjà configuré, « no » déclenche une recherche DNS qui bloque et fait perdre les lignes suivantes. Les scripts suivants lisent l'invite (`getPrompt()`) avant d'agir et répondent eux-mêmes aux invites Password, yes/no et confirm.
4. **`mode tunnel` sous `crypto ipsec transform-set`** : PT n'ouvre pas de sous-mode ; la ligne est refusée et le ` exit` suivant fait sortir du mode configuration (le reste de la config était perdu). Lignes retirées (le mode tunnel est implicite). Corrigé aussi dans `configs/R-DOUALA.txt` et `configs/R-SIEGE-YAOUNDE.txt`.
5. **Mot-clé `log` dans les ACL** : refusé par PT. Retiré dans `configs/R-SIEGE-YAOUNDE.txt` et réinséré par numéro de séquence.
6. **Lecture des sorties par script** : `getOutput()` a un tampon limité ; les longues sorties (`show running-config`, `show ip route` du Siège, `show crypto ipsec sa`) sont tronquées. Les `running-config` ont donc été exportées par l'interface (Config > Export) et les SA IPsec capturées à l'écran.
7. **Conséquence voulue de l'ACL `ACL_FILTER_AGENCES`** : la ligne `deny 10.20.0.0/16 → 10.20.0.0/16` bloque aussi les réponses ICMP. Depuis R-SIEGE-YAOUNDE, les pings vers les agences (test J1) échouent désormais. Pour les rejouer, ajouter temporairement `permit icmp any any echo-reply` avant la ligne 155, ou retirer l'`access-group` le temps du test.
8. **Messagerie (16/12)** : le client mail des PC Packet Tracer refuse `douala@cep.local` (« Invalid email address entered ») et accepte `douala@cep.cm`. Corrigé le 16/12 : domaine de SRV-MAIL passé en `cep.cm` (le DNS reste `cep.local`). L'envoi Douala → Garoua avec réception POP3 reste à faire. La saisie du mot de passe de chaque compte dans le client mail est laissée au groupe.

## Scripts de module Packet Tracer (`docs/pt_scripts/`)

| Fichier | Rôle |
|---|---|
| `01_topologie.js` | Création des équipements, noms, liens Ethernet, IP fixes |
| `02_configurations.js` | Premier envoi des 9 configurations (partiellement perdu, voir problème 3) |
| `03_switchs_reload.js` | Renvoi aux switchs, `write memory`, `reload` des 2 routeurs sous licence |
| `05_routeurs_complet.js` | Renvoi complet aux 5 routeurs avec gestion des invites |
| `06_diag_douala.js` | Diagnostic ligne par ligne (a révélé le problème 4) |
| `07_douala_siege.js` | Configuration finale de R-DOUALA et R-SIEGE (VPN corrigé) |
| `09_acl_export.js` | Correctif ACL + premier export |
| `11_export_tests.js` | Export des sorties de test |
| `04`, `08`, `10` | Essais remplacés par les suivants (supprimés du dépôt) |

Le module de script doit avoir les privilèges Application, Simulation, Get/Change Network Info, Misc UI, Change UI et File Operations (onglet General).

## Décisions prises

- Mots de passe très simples, noms du Jour 3 conservés (`admin_cep`, `cep.local`).
- Bonus inclus (double lien Siège–Douala).
- Le réseau WAN 5 (10.20.1.160/30) n'est **pas** annoncé dans OSPF : il sert uniquement aux routes flottantes et au VPN de secours, comme dans le guide Jour 3.

## Points d'attention relevés (documents du groupe, non modifiés)

1. Le Livrable Jour 1 annonce 4 serveurs PT mais en liste 5 (DNS, DHCP, MAIL, WEB-DMZ, PUBLIC-FAI). La maquette en contient 5.
2. Le test J3-T1 exige un « PC Gestion » en VLAN 99 qu'aucun guide ne décrit. À ajouter : PC-ADMIN sur SW-SIEGE-YAOUNDE Fa0/21, IP 10.20.1.171/29, passerelle 10.20.1.169.
3. IPsec demande la licence `securityk9` sur R-SIEGE-YAOUNDE et R-DOUALA, avec un `reload` (bloc 0 des fichiers de ces deux routeurs).
4. Les serveurs, les pools DHCP et les PC se règlent dans l'interface graphique de Packet Tracer : ils ne sont pas dans les scripts CLI (voir `guide.md`).

## Étapes suivantes

1. Restent : envoi de mail Douala → Garoua (mots de passe à saisir par le groupe) puis capture R14 du cahier de recette ; PowerPoint (20 slides) ; test d'ouverture du .pkt sur le poste de soutenance (PT 9 contre 8.x) ; dépôt Moodle avant le 17/12 à 23:58.
