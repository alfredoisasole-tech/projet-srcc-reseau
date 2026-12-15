Dabare-Technology | Projet Microfinance CEP — Guide Pratique Jour 2 • Scripts CLI & Recette

| **DABARE-TECHNOLOGY  │  GUIDE PRATIQUE JOUR 2 • SCRIPTS CLI ****&**** RECETTE** **Guide Opérationnel Jour 2 : Scripts CLI Switches, OSPF ****&**** DHCP** Configurations Cisco IOS complètes (2960 & 2911), paramétrage SRV-DHCP et plan de validation J2 |
| --- |

| **Client :** | Microfinance Cam-Épargne Plus (CEP) | **Prestataire :** | Dabare-Technology (6 étudiants) |
| --- | --- | --- | --- |
| **Phase Projet :** | Jour 2 — Routage & Commutation | **Technologies :** | VLANs 802.1Q, OSPF Area 0, DHCP Relay |

**01  ****Étape 1 — Configuration des 4 Commutateurs Cisco 2960 (VLANs ****&**** Trunks)**

Collez chacun des blocs suivants dans l'onglet CLI des commutateurs correspondants dans Packet Tracer (mode privilégié enable > conf t) :

| **CISCO IOS CLI (JOUR 2)  │  1. SW-SIEGE-YAOUNDE (VLANs 10, 20, 30, 99 + Trunk Gig0/1)** |
| --- |
| enable configure terminal hostname SW-SIEGE-YAOUNDE no ip domain-lookup ! ! --- Creation des 4 VLANs du Siege --- vlan 10  name UTILISATEURS_SIEGE vlan 20  name SALLE_SERVEURS vlan 30  name DMZ_INTRANET vlan 99  name GESTION_ADMIN exit ! ! --- Port Uplink Trunk vers R-SIEGE-YAOUNDE (Gig0/0) --- interface GigabitEthernet0/1  description TRUNK_VERS_R_SIEGE_YAOUNDE  switchport mode trunk  switchport trunk allowed vlan 10,20,30,99  no shutdown ! ! --- Ports Access Utilisateurs Siege (VLAN 10) --- interface range FastEthernet0/1 - 10  description PORTS_PC_UTILISATEURS_SIEGE  switchport mode access  switchport access vlan 10  spanning-tree portfast  no shutdown ! ! --- Ports Access Salle Serveurs (VLAN 20 : DNS .98, DHCP .99, Mail .100) --- interface range FastEthernet0/11 - 15  description PORTS_SERVEURS_INTERNES  switchport mode access  switchport access vlan 20  spanning-tree portfast  no shutdown ! ! --- Ports Access DMZ (VLAN 30 : Web intranet.cep.local .114) --- interface range FastEthernet0/16 - 20  description PORTS_DMZ_WEB  switchport mode access  switchport access vlan 30  spanning-tree portfast  no shutdown ! ! --- Ports Access Gestion (VLAN 99) --- interface range FastEthernet0/21 - 24  description PORTS_ADMINISTRATION  switchport mode access  switchport access vlan 99  spanning-tree portfast  no shutdown ! ! --- Interface virtuelle d'administration SVI VLAN 99 --- interface Vlan99  description MANAGEMENT_SW_SIEGE  ip address 10.20.1.170 255.255.255.248  no shutdown ! ip default-gateway 10.20.1.169 end write memory |

| **CISCO IOS CLI (JOUR 2)  │  2. SW-DOUALA, SW-BAFOUSSAM ****&**** SW-GAROUA (VLANs 10 ****&**** 99)** |
| --- |
| ! === SUR SW-DOUALA === enable configure terminal hostname SW-DOUALA no ip domain-lookup vlan 10  name UTILISATEURS_DOUALA vlan 99  name GESTION_DOUALA exit interface GigabitEthernet0/1  switchport mode trunk  switchport trunk allowed vlan 10,99  no shutdown interface range FastEthernet0/1 - 20  switchport mode access  switchport access vlan 10  spanning-tree portfast  no shutdown interface range FastEthernet0/21 - 24  switchport mode access  switchport access vlan 99  spanning-tree portfast  no shutdown interface Vlan99  ip address 10.20.1.178 255.255.255.248  no shutdown ip default-gateway 10.20.1.177 end write memory  ! === SUR SW-BAFOUSSAM === enable configure terminal hostname SW-BAFOUSSAM no ip domain-lookup vlan 10  name UTILISATEURS_BAFOUSSAM vlan 99  name GESTION_BAFOUSSAM exit interface GigabitEthernet0/1  switchport mode trunk  switchport trunk allowed vlan 10,99  no shutdown interface range FastEthernet0/1 - 20  switchport mode access  switchport access vlan 10  spanning-tree portfast  no shutdown interface range FastEthernet0/21 - 24  switchport mode access  switchport access vlan 99  spanning-tree portfast  no shutdown interface Vlan99  ip address 10.20.1.186 255.255.255.248  no shutdown ip default-gateway 10.20.1.185 end write memory  ! === SUR SW-GAROUA === enable configure terminal hostname SW-GAROUA no ip domain-lookup vlan 10  name UTILISATEURS_GAROUA vlan 99  name GESTION_GAROUA exit interface GigabitEthernet0/1  switchport mode trunk  switchport trunk allowed vlan 10,99  no shutdown interface range FastEthernet0/1 - 20  switchport mode access  switchport access vlan 10  spanning-tree portfast  no shutdown interface range FastEthernet0/21 - 24  switchport mode access  switchport access vlan 99  spanning-tree portfast  no shutdown interface Vlan99  ip address 10.20.1.194 255.255.255.248  no shutdown ip default-gateway 10.20.1.193 end write memory |

**02  ****Étape 2 — Configuration des Routeurs (Inter-VLAN, OSPF Area 0 ****&**** Relais DHCP)**

| **CISCO IOS CLI (JOUR 2)  │  1. R-SIEGE-YAOUNDE (Router-on-a-Stick, OSPF Area 0 ****&**** Default Route)** |
| --- |
| enable configure terminal hostname R-SIEGE-YAOUNDE ! ! --- Sous-interfaces Router-on-a-Stick (VLANs 10, 20, 30, 99) --- interface GigabitEthernet0/0  no shutdown ! interface GigabitEthernet0/0.10  description GW_VLAN10_UTILISATEURS_SIEGE  encapsulation dot1Q 10  ip address 10.20.0.129 255.255.255.128  ip helper-address 10.20.1.99 ! interface GigabitEthernet0/0.20  description GW_VLAN20_SALLE_SERVEURS  encapsulation dot1Q 20  ip address 10.20.1.97 255.255.255.240 ! interface GigabitEthernet0/0.30  description GW_VLAN30_DMZ  encapsulation dot1Q 30  ip address 10.20.1.113 255.255.255.240 ! interface GigabitEthernet0/0.99  description GW_VLAN99_GESTION_SIEGE  encapsulation dot1Q 99  ip address 10.20.1.169 255.255.255.248 ! ! --- Route par defaut vers le FAI (10.20.1.158) --- ip route 0.0.0.0 0.0.0.0 10.20.1.158 ! ! --- Protocole de routage OSPF Area 0 + Propagation Route par Defaut --- router ospf 1  router-id 1.1.1.1  passive-interface GigabitEthernet0/0.10  passive-interface GigabitEthernet0/0.20  passive-interface GigabitEthernet0/0.30  passive-interface GigabitEthernet0/0.99  passive-interface GigabitEthernet0/1  network 10.20.0.128 0.0.0.127 area 0  network 10.20.1.96 0.0.0.15 area 0  network 10.20.1.112 0.0.0.15 area 0  network 10.20.1.168 0.0.0.7 area 0  network 10.20.1.144 0.0.0.3 area 0  network 10.20.1.148 0.0.0.3 area 0  network 10.20.1.152 0.0.0.3 area 0  default-information originate ! end write memory |

| **CISCO IOS CLI (JOUR 2)  │  2. R-DOUALA, R-BAFOUSSAM, R-GAROUA (OSPF + ip helper) ****&**** R-FAI** |
| --- |
| ! === SUR R-DOUALA === enable configure terminal hostname R-DOUALA interface GigabitEthernet0/0  no shutdown interface GigabitEthernet0/0.10  description GW_VLAN10_DOUALA  encapsulation dot1Q 10  ip address 10.20.0.1 255.255.255.128  ip helper-address 10.20.1.99 interface GigabitEthernet0/0.99  description GW_VLAN99_GESTION_DOUALA  encapsulation dot1Q 99  ip address 10.20.1.177 255.255.255.248 router ospf 1  router-id 2.2.2.2  passive-interface GigabitEthernet0/0.10  passive-interface GigabitEthernet0/0.99  network 10.20.0.0 0.0.0.127 area 0  network 10.20.1.176 0.0.0.7 area 0  network 10.20.1.144 0.0.0.3 area 0 end write memory  ! === SUR R-BAFOUSSAM === enable configure terminal hostname R-BAFOUSSAM interface GigabitEthernet0/0  no shutdown interface GigabitEthernet0/0.10  description GW_VLAN10_BAFOUSSAM  encapsulation dot1Q 10  ip address 10.20.1.1 255.255.255.192  ip helper-address 10.20.1.99 interface GigabitEthernet0/0.99  description GW_VLAN99_GESTION_BAFOUSSAM  encapsulation dot1Q 99  ip address 10.20.1.185 255.255.255.248 router ospf 1  router-id 3.3.3.3  passive-interface GigabitEthernet0/0.10  passive-interface GigabitEthernet0/0.99  network 10.20.1.0 0.0.0.63 area 0  network 10.20.1.184 0.0.0.7 area 0  network 10.20.1.148 0.0.0.3 area 0 end write memory  ! === SUR R-GAROUA === enable configure terminal hostname R-GAROUA interface GigabitEthernet0/0  no shutdown interface GigabitEthernet0/0.10  description GW_VLAN10_GAROUA  encapsulation dot1Q 10  ip address 10.20.1.65 255.255.255.224  ip helper-address 10.20.1.99 interface GigabitEthernet0/0.99  description GW_VLAN99_GESTION_GAROUA  encapsulation dot1Q 99  ip address 10.20.1.193 255.255.255.248 router ospf 1  router-id 4.4.4.4  passive-interface GigabitEthernet0/0.10  passive-interface GigabitEthernet0/0.99  network 10.20.1.64 0.0.0.31 area 0  network 10.20.1.192 0.0.0.7 area 0  network 10.20.1.152 0.0.0.3 area 0 end write memory  ! === SUR R-FAI : ne pas router 10.20.0.0/16 dans cette maquette === ! Les reponses du serveur public ciblent 10.20.1.157 apres PAT (J3). |

**03  ****Étape 3 — Paramétrage du Serveur DHCP Centralisé (SRV-DHCP)**

Branchez le serveur SRV-DHCP sur le port FastEthernet0/12 de SW-SIEGE-YAOUNDE (VLAN 20), configurez son IP statique (IP : 10.20.1.99, Masque : 255.255.255.240, Passerelle : 10.20.1.97, DNS : 10.20.1.98), puis ouvrez l'onglet Services > DHCP :

- **1. Activer le service : **Cochez Service : On.

- **2. Créer le pool du Siège (POOL_SIEGE) : **Pool Name = POOL_SIEGE | Default Gateway = 10.20.0.129 | DNS Server = 10.20.1.98 | Start IP = 10.20.0.135 | Subnet Mask = 255.255.255.128 | Max Users = 115 -> Cliquez sur Add (ou Save sur serverPool).

- **3. Créer le pool de Douala (POOL_DOUALA) : **Pool Name = POOL_DOUALA | Default Gateway = 10.20.0.1 | DNS Server = 10.20.1.98 | Start IP = 10.20.0.10 | Subnet Mask = 255.255.255.128 | Max Users = 115 -> Cliquez sur Add.

- **4. Créer le pool de Bafoussam (POOL_BAFOUSSAM) : **Pool Name = POOL_BAFOUSSAM | Default Gateway = 10.20.1.1 | DNS Server = 10.20.1.98 | Start IP = 10.20.1.10 | Subnet Mask = 255.255.255.192 | Max Users = 50 -> Cliquez sur Add.

- **5. Créer le pool de Garoua (POOL_GAROUA) : **Pool Name = POOL_GAROUA | Default Gateway = 10.20.1.65 | DNS Server = 10.20.1.98 | Start IP = 10.20.1.70 | Subnet Mask = 255.255.255.224 | Max Users = 25 -> Cliquez sur Add.

**04  ****Étape 4 — Tests de Validation ****&**** Preuves pour le Cahier de Recette (Jalon J2)**

| **Test ID** | **Objectif du Test** | **Commande / Manipulation** | **Résultat Attendu (À Capturer)** |
| --- | --- | --- | --- |
| **J2-T1** | Vérification des VLANs et Trunks | Sur SW-SIEGE : show vlan brief et show interfaces trunk | VLANs 10, 20, 30, 99 actifs ; port Gig0/1 en mode trunking (802.1Q). |
| **J2-T2** | Convergence des voisins OSPF | Sur R-SIEGE-YAOUNDE : show ip ospf neighbor | 3 voisins en état FULL/- (2.2.2.2 Douala, 3.3.3.3 Bafoussam, 4.4.4.4 Garoua). |
| **J2-T3** | Propagation route par défaut FAI | Sur R-DOUALA, R-BAFOUSSAM, R-GAROUA : show ip route | Présence de la ligne « O*E2 0.0.0.0/0 [110/1] via 10.20.1.145 (ou .149 / .153) ». |
| **J2-T4** | Attribution DHCP relayée | Sur 1 PC de chaque site : Desktop > IP Configuration > cocher DHCP | Obtention automatique d'une IP valide dans le sous-réseau du site + GW + DNS 10.20.1.98. |
| **J2-T5** | Connectivité intersites avant les ACL J3 | Depuis un PC de Garoua : ping vers l’adresse DHCP réelle d’un PC de Douala. Depuis le routeur du siège : ping 10.20.1.158. | Les deux tests répondent. La sortie Internet depuis un PC sera validée après le PAT (J3). |

UCAC-ICAM • Livrable Projet Réseau & Couches Hautes • Page  /