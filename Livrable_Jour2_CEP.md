Dabare-Technology | Projet Microfinance CEP — Livrable Jour 2 • Routage & Commutation

| **DABARE-TECHNOLOGY  │  LIVRABLE JOUR 2 • ROUTAGE ****&**** COMMUTATION** **Ingénierie du Routage OSPF, Commutation VLAN ****&**** Relais DHCP** Segmentation logique 802.1Q, justification comparative OSPF vs RIP/EIGRP et centralisation DHCP — CEP |
| --- |

| **Client :** | Microfinance Cam-Épargne Plus (CEP) | **Prestataire :** | Dabare-Technology (6 étudiants) |
| --- | --- | --- | --- |
| **Phase Projet :** | Jour 2 — Routage & Commutation | **Technologies :** | VLANs 802.1Q, OSPF Area 0, DHCP Relay |

**01  ****Architecture de Commutation ****&**** Segmentation VLAN (802.1Q)**

Conformément au cahier des charges de Cam-Épargne Plus (CEP), le réseau local de chaque site est segmenté au niveau 2 (couche liaison de données) à l'aide de VLANs dédiés afin d'isoler les flux utilisateurs, les serveurs critiques, la zone démilitarisée (DMZ) et le trafic d'administration des équipements. Le routage inter-VLAN est assuré sur chaque site par la technique Router-on-a-Stick (sous-interfaces dot1Q sur le port GigabitEthernet0/0 de chaque routeur).

| **Précision d'ingénierie sur les VLANs de Gestion (VLAN 99) inter-sites :** **• Évitement de tout chevauchement Layer 3 : **Les 4 sites étant séparés par des liaisons WAN routées, chaque site dispose de son propre sous-réseau de gestion /29 dédié (pris dans la réserve 10.20.1.168–10.20.1.199 de 10.20.0.0/16) : Siège Yaoundé (10.20.1.168/29), Douala (10.20.1.176/29), Bafoussam (10.20.1.184/29) et Garoua (10.20.1.192/29). Ainsi, chaque commutateur possède une IP SVI routable sans conflit dans OSPF. |
| --- |

| **Site** | **VLAN ID ****&**** Nom** | **Sous-réseau / Masque** | **Passerelle Routeur (dot1Q)** | **Ports Commutateur Affectés** |
| --- | --- | --- | --- | --- |
| **Siège Yaoundé** **(SW-SIEGE)** | VLAN 10 — UTILISATEURS VLAN 20 — SERVEURS VLAN 30 — DMZ VLAN 99 — GESTION | 10.20.0.128 /25 10.20.1.96 /28 10.20.1.112 /28 10.20.1.168 /29 | Gig0/0.10 : 10.20.0.129 Gig0/0.20 : 10.20.1.97 Gig0/0.30 : 10.20.1.113 Gig0/0.99 : 10.20.1.169 | Fa0/1–10 (Access VLAN 10) Fa0/11–15 (Access VLAN 20) Fa0/16–20 (Access VLAN 30) Fa0/21–24 (Access VLAN 99) │ Gig0/1 Trunk |
| **Agence Douala** **(SW-DOUALA)** | VLAN 10 — UTILISATEURS VLAN 99 — GESTION | 10.20.0.0 /25 10.20.1.176 /29 | Gig0/0.10 : 10.20.0.1 Gig0/0.99 : 10.20.1.177 | Fa0/1–20 (Access VLAN 10) Fa0/21–24 (Access VLAN 99) │ Gig0/1 Trunk |
| **Agence Bafoussam** **(SW-BAFOUSSAM)** | VLAN 10 — UTILISATEURS VLAN 99 — GESTION | 10.20.1.0 /26 10.20.1.184 /29 | Gig0/0.10 : 10.20.1.1 Gig0/0.99 : 10.20.1.185 | Fa0/1–20 (Access VLAN 10) Fa0/21–24 (Access VLAN 99) │ Gig0/1 Trunk |
| **Agence Garoua** **(SW-GAROUA)** | VLAN 10 — UTILISATEURS VLAN 99 — GESTION | 10.20.1.64 /27 10.20.1.192 /29 | Gig0/0.10 : 10.20.1.65 Gig0/0.99 : 10.20.1.193 | Fa0/1–20 (Access VLAN 10) Fa0/21–24 (Access VLAN 99) │ Gig0/1 Trunk |

**02  ****Justification Technique du Routage OSPF (Area 0) face à RIP et EIGRP**

Le cahier des charges demande de déployer OSPF (zone 0) entre les routeurs de Cam-Épargne Plus et d'en justifier le choix par rapport aux protocoles RIP et EIGRP. Le tableau comparatif ci-dessous synthétise les critères déterminants pour une institution financière multi-sites :

| **Critère Technique** | **OSPFv2 (Choix Retenu — Area 0)** | **RIPv2** | **EIGRP** |
| --- | --- | --- | --- |
| **Famille ****&**** Algorithme** | État de liens (Link-State) — Algorithme Dijkstra (SPF). | Vecteur de distance — Bellman-Ford. | Vecteur de distance avancé (Hybride) — Algorithme DUAL. |
| **Standardisation ****&**** Évolutivité** | Standard ouvert IETF (RFC 2328) : interopérable avec tout équipementier (Cisco, Fortinet, Juniper, Huawei). | Standard ouvert IETF (RFC 2453) mais limité à 15 sauts maximum (inadapté à la croissance). | Protocole historiquement propriétaire Cisco (RFC 7868 limité) : enfermement fournisseur. |
| **Temps de Convergence** | Très rapide (< 1 à 2 s avec Hello/Dead optimisés) : recalcul immédiat dès un changement de topologie. | Lente (30 s par mise à jour périodique, jusqu'à 180 s Hold-down) : risque de perte de transactions. | Très rapide (< 1 s grâce aux Feasible Successors précalculés). |
| **Métrique ****&**** Bande Passante** | Coût (Cost = 10^8 / Bande passante) : privilégie intelligemment les liaisons haut débit. | Nombre de sauts (Hop count) : ne distingue pas un lien Fibre 1 Gbps d'un lien Série 64 kbps. | Métrique composite (Bande passante + Délai). |
| **Support VLSM ****&**** Hiérarchie** | Support natif du VLSM/CIDR et découpage hiérarchique en zones (Area 0 backbone) pour limiter la taille des LSDB. | Supporte le VLSM mais aucune hiérarchie de zones (diffusion plate de toute la table). | Supporte le VLSM mais sans notion native de zones hiérarchiques multi-aires. |
| **Verdict pour la Microfinance CEP** | OPTIMAL : Standard ouvert, rapide, hiérarchique, sans limite de sauts et prêt pour l'extension future de CEP. | ÉCARTÉ : Trop lent à converger et aveugle à la bande passante pour des flux bancaires. | ÉCARTÉ : Dépendance propriétaire Cisco contraignante pour les appels d'offres futurs. |

**03  ****Centralisation DHCP, Relais (ip helper-address) et Route par Défaut FAI**

- **1. Architecture DHCP Centralisée (SRV-DHCP — 10.20.1.99) : **Plutôt que de maintenir 4 serveurs DHCP dispersés dans chaque agence, l'ensemble des baux IP est géré depuis un serveur unique situé dans la salle serveurs sécurisée du Siège à Yaoundé (VLAN 20 — 10.20.1.99). Cela simplifie l'audit, le suivi des adresses attribuées et la distribution uniforme du serveur DNS interne (10.20.1.98).

- **2. Fonctionnement du Relais DHCP (ip helper-address 10.20.1.99) : **Les trames DHCP Discover émises en broadcast UDP (port 67) par les postes des agences étant bloquées par défaut par les routeurs, la commande « ip helper-address 10.20.1.99 » est configurée sur chaque sous-interface passerelle utilisateur (Gig0/0.10 de R-SIEGE, R-DOUALA, R-BAFOUSSAM et R-GAROUA). Le routeur convertit le broadcast en paquet unicast relayé vers 10.20.1.99 en renseignant le champ GIADDR, permettant à SRV-DHCP d'identifier automatiquement le pool correspondant à l'agence.

- **3. Propagation de la Route par Défaut vers Internet (R-FAI) : **Sur R-SIEGE-YAOUNDE, une route statique par défaut pointe vers le routeur opérateur R-FAI (« ip route 0.0.0.0 0.0.0.0 10.20.1.158 »). La commande « default-information originate » dans le processus OSPF 1 injecte automatiquement cette route par défaut (type O*E2) dans les tables de routage de R-DOUALA, R-BAFOUSSAM et R-GAROUA.

| **Nom du Pool DHCP (sur SRV-DHCP)** | **Site Cible** | **Passerelle Défaut** | **Serveur DNS** | **Première IP Attribuée** | **Masque** | **Max Utilisateurs** |
| --- | --- | --- | --- | --- | --- | --- |
| **POOL_SIEGE** | Siège Yaoundé (VLAN 10) | 10.20.0.129 | 10.20.1.98 | 10.20.0.135 | 255.255.255.128 | 115 |
| **POOL_DOUALA** | Agence Douala (VLAN 10) | 10.20.0.1 | 10.20.1.98 | 10.20.0.10 | 255.255.255.128 | 115 |
| **POOL_BAFOUSSAM** | Agence Bafoussam (VLAN 10) | 10.20.1.1 | 10.20.1.98 | 10.20.1.10 | 255.255.255.192 | 50 |
| **POOL_GAROUA** | Agence Garoua (VLAN 10) | 10.20.1.65 | 10.20.1.98 | 10.20.1.70 | 255.255.255.224 | 25 |

UCAC-ICAM • Livrable Projet Réseau & Couches Hautes • Page  /