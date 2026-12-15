Dabare-Technology | Projet Microfinance CEP — Guide Pratique Jour 1 • Visio, PT & Gantt

| **DABARE-TECHNOLOGY  │  GUIDE PRATIQUE JOUR 1 • VISIO, PT ****&**** GANTT** **Guide Opérationnel Jour 1 : MS Visio, Packet Tracer ****&**** GanttProject** Modélisation de la topologie en étoile, montage du squelette câblé, scripts IP de base et planning prévisionnel |
| --- |

| **Client :** | Microfinance Cam-Épargne Plus (CEP) | **Prestataire :** | Dabare-Technology (6 étudiants) |
| --- | --- | --- | --- |
| **Phase Projet :** | Jour 1 — Cadrage & Squelette Réseau | **Réseau ****&**** Bonus :** | 10.20.0.0/16 + Double Lien Flottant |

**01  ****Étape 1 — Modélisation de l'Architecture sur MS Visio**

Le schéma Visio sera inséré dans le rapport final et projeté lors de la soutenance. Veillez à respecter ces consignes graphiques :

- **1. Disposition en étoile centrée sur Yaoundé : **Placez le cadre « SIÈGE YAOUNDÉ (10.20.0.128/25 | VLANs 10, 20, 30 et 99) » au centre de la feuille (format A4/A3 Paysage). Disposez autour : « AGENCE DOUALA (10.20.0.0/25) » à gauche, « AGENCE BAFOUSSAM (10.20.1.0/26) » en haut à droite, « AGENCE GAROUA (10.20.1.64/27) » en bas à droite, et le nuage « INTERNET / FAI (200.100.50.0/24) » en haut à gauche.

- **2. Mise en évidence du Pare-Feu, de la DMZ et du Tunnel VPN : **À l'intérieur du Siège, séparez visuellement trois sous-blocs colorés : LAN Utilisateurs (Bleu), Salle Serveurs VLAN 20 (Vert : DNS, DHCP, Mail) et Zone DMZ VLAN 30 (Orange/Rouge : Serveur Web intranet.cep.local). Placez une icône « Pare-Feu / Firewall » à l'entrée de la DMZ et du routeur R-SIEGE-YAOUNDE. Tracez un cylindre ou halo violet autour du lien WAN 1 (Siège ↔ Douala) annoté « Tunnel VPN IPsec Site-à-Site ».

- **3. Représentation du Bonus (Double liaison Siège–Douala) : **Tracez un premier trait plein pour WAN 1 Principal (10.20.1.144/30 — OSPF) et un second trait en pointillés rouges pour WAN 5 Secours (10.20.1.160/30 — routes flottantes AD 120 et IPsec de secours). Indiquez un VLAN 99 /29 par site : 10.20.1.168, .176, .184 et .192, dans l’ordre Siège, Douala, Bafoussam, Garoua.

- **4. Exportation : **Enregistrez « Architecture_CEP.vsdx » et exportez en PNG haute résolution (« Architecture_CEP.png »).

**02  ****Étape 2 — Câblage du Squelette dans Cisco Packet Tracer 8.x**

| **Manipulation matérielle obligatoire AVANT d'allumer les routeurs Cisco 2911 :** **• Insertion des modules Série HWIC-2T : **Éteignez chaque routeur Cisco 2911 (onglet Physical > bouton vert) avant d'insérer les cartes Série « HWIC-2T » : **• • R-SIEGE-YAOUNDE : **Insérez 2 cartes HWIC-2T (Slot 0 -> S0/0/0 et S0/0/1 ; Slot 1 -> S0/1/0 et S0/1/1). **• • R-DOUALA : **Insérez 1 carte HWIC-2T (Slot 0 -> S0/0/0 lien principal et S0/0/1 lien secours Bonus). **• • R-BAFOUSSAM et R-GAROUA : **Insérez 1 carte HWIC-2T chacun (Slot 0 -> S0/0/0). **• • R-FAI : **Aucune carte Série nécessaire (utilise ses ports intégrés GigabitEthernet0/0 et GigabitEthernet0/1). |
| --- |

**2.1 Table de Câblage Exacte du Squelette Réseau**

| **Liaison** | **Équipement A (Interface)** | **Type Câble** | **Équipement B (Interface)** | **Sous-réseau** |
| --- | --- | --- | --- | --- |
| **LAN Siège (Trunk)** | R-SIEGE-YAOUNDE (Gig0/0) | Copper Straight-Through | SW-SIEGE-YAOUNDE (Gig0/1) | VLANs 10, 20, 30, 99 |
| **LAN Douala (Trunk)** | R-DOUALA (Gig0/0) | Copper Straight-Through | SW-DOUALA (Gig0/1) | VLANs 10, 99 |
| **LAN Bafoussam (Trunk)** | R-BAFOUSSAM (Gig0/0) | Copper Straight-Through | SW-BAFOUSSAM (Gig0/1) | VLANs 10, 99 |
| **LAN Garoua (Trunk)** | R-GAROUA (Gig0/0) | Copper Straight-Through | SW-GAROUA (Gig0/1) | VLANs 10, 99 |
| **WAN 1 : Siège ↔ Douala** | R-SIEGE-YAOUNDE (S0/0/0) | Serial DCE (1er clic Siège) | R-DOUALA (S0/0/0) | 10.20.1.144 /30 |
| **WAN 2 : Siège ↔ Bafoussam** | R-SIEGE-YAOUNDE (S0/0/1) | Serial DCE (1er clic Siège) | R-BAFOUSSAM (S0/0/0) | 10.20.1.148 /30 |
| **WAN 3 : Siège ↔ Garoua** | R-SIEGE-YAOUNDE (S0/1/0) | Serial DCE (1er clic Siège) | R-GAROUA (S0/0/0) | 10.20.1.152 /30 |
| **WAN 4 : Siège ↔ FAI** | R-SIEGE-YAOUNDE (Gig0/1) | Copper Cross-Over | R-FAI (Gig0/0) | 10.20.1.156 /30 |
| **WAN 5 [Bonus] : Douala Sec.** | R-SIEGE-YAOUNDE (S0/1/1) | Serial DCE (1er clic Siège) | R-DOUALA (S0/0/1) | 10.20.1.160 /30 |
| **LAN Public FAI** | R-FAI (Gig0/1) | Copper Cross-Over | SRV-PUBLIC-FAI (Fa0) | 200.100.50.0 /24 |

**03  ****Étape 3 — Scripts CLI Jour 1 (Adressage des Interfaces ****&**** Tests Directs)**

À la fin du Jour 1, l'objectif du jalon est que le squelette soit câblé et que toutes les liaisons directes soient joignables par ping. Collez ces configurations minimales d'adressage de base sur les routeurs :

| **CISCO IOS CLI (JOUR 1 — ADRESSAGE DE BASE)  │  1. R-SIEGE-YAOUNDE (Interfaces WAN ****&**** Liaison FAI)** |
| --- |
| enable configure terminal hostname R-SIEGE-YAOUNDE no ip domain-lookup ! interface GigabitEthernet0/0  no shutdown ! interface Serial0/0/0  description WAN1_VERS_DOUALA_PRINCIPAL  ip address 10.20.1.145 255.255.255.252  clock rate 64000  no shutdown ! interface Serial0/0/1  description WAN2_VERS_BAFOUSSAM  ip address 10.20.1.149 255.255.255.252  clock rate 64000  no shutdown ! interface Serial0/1/0  description WAN3_VERS_GAROUA  ip address 10.20.1.153 255.255.255.252  clock rate 64000  no shutdown ! interface GigabitEthernet0/1  description WAN4_VERS_FAI_INTERNET  ip address 10.20.1.157 255.255.255.252  no shutdown ! interface Serial0/1/1  description WAN5_BONUS_DOUALA_SECOURS  ip address 10.20.1.161 255.255.255.252  clock rate 64000  no shutdown ! end write memory |

| **CISCO IOS CLI (JOUR 1 — ADRESSAGE DE BASE)  │  2. R-DOUALA, R-BAFOUSSAM, R-GAROUA ****&**** R-FAI** |
| --- |
| ! === SUR R-DOUALA === enable configure terminal hostname R-DOUALA no ip domain-lookup interface GigabitEthernet0/0  no shutdown interface Serial0/0/0  description WAN1_PRINCIPAL_VERS_SIEGE  ip address 10.20.1.146 255.255.255.252  no shutdown interface Serial0/0/1  description WAN5_BONUS_SECOURS_VERS_SIEGE  ip address 10.20.1.162 255.255.255.252  no shutdown end write memory  ! === SUR R-BAFOUSSAM === enable configure terminal hostname R-BAFOUSSAM no ip domain-lookup interface GigabitEthernet0/0  no shutdown interface Serial0/0/0  description WAN2_VERS_SIEGE  ip address 10.20.1.150 255.255.255.252  no shutdown end write memory  ! === SUR R-GAROUA === enable configure terminal hostname R-GAROUA no ip domain-lookup interface GigabitEthernet0/0  no shutdown interface Serial0/0/0  description WAN3_VERS_SIEGE  ip address 10.20.1.154 255.255.255.252  no shutdown end write memory  ! === SUR R-FAI === enable configure terminal hostname R-FAI no ip domain-lookup interface GigabitEthernet0/0  description VERS_R_SIEGE_YAOUNDE  ip address 10.20.1.158 255.255.255.252  no shutdown interface GigabitEthernet0/1  description VERS_SERVEUR_PUBLIC_INTERNET  ip address 200.100.50.1 255.255.255.0  no shutdown end write memory |

**04  ****Étape 4 — Exploitation du Planning Prévisionnel dans GanttProject**

Un fichier prêt à l'emploi « Planning_Previsionnel_CEP_6Etudiants.gan » est inclus dans l'archive du Jour 1. Pour générer vos captures pour le rapport :

- **1. Ouvrir le fichier : **Lancez GanttProject > Fichier > Ouvrir > sélectionnez « Planning_Previsionnel_CEP_6Etudiants.gan ».

- **2. Vérifier les 6 ressources et les jalons : **Contrôlez les noms, les affectations et les dates provisoires dans « Ressources » et « Gantt ». Ajustez le départ à la date réelle ; les dépendances J1 à J5 sont conservées.

- **3. Exporter le planning prévisionnel : **Cliquez sur Projet > Exporter > Image PNG (« Gantt_Previsionnel_CEP.png ») et sauvegardez une copie du fichier sous « Planning_Reel_CEP_6Etudiants.gan » que vous mettrez à jour au Jour 4 pour illustrer les écarts réels.

UCAC-ICAM • Livrable Projet Réseau & Couches Hautes • Page  /