Dabare-Technology | Projet Microfinance CEP — Livrable Jour 1 • Cadrage & Adressage VLSM

| **DABARE-TECHNOLOGY  │  LIVRABLE JOUR 1 • CADRAGE ****&**** ADRESSAGE VLSM** **Cadrage Projet, Architecture ****&**** Plan d'Adressage VLSM — Microfinance CEP** Analyse des besoins, choix techniques (Pare-feu/DMZ & Bonus), plan d'adressage 10.20.0.0/16 et planification des ressources |
| --- |

| **Client :** | Microfinance Cam-Épargne Plus (CEP) | **Prestataire :** | Dabare-Technology (6 étudiants) |
| --- | --- | --- | --- |
| **Phase Projet :** | Jour 1 — Cadrage & Squelette Réseau | **Réseau ****&**** Bonus :** | 10.20.0.0/16 + Double Lien Flottant |

**01  ****Contexte de la Mission et Périmètre Technique Validé**

La société de prestation de services informatiques Dabare-Technology a remporté l'appel d'offres de la microfinance Cam-Épargne Plus (CEP), institution financière nouvellement créée souhaitant déployer son système d'information multi-sites en moins de trois mois à partir d'une feuille de route vierge. L'équipe projet est composée de 6 étudiants chargés de concevoir, maquetter, sécuriser et documenter l'infrastructure complète en 4 jours (soutenance le 5e jour).

| **Note méthodologique importante (Cohérence Périmètre : 4 Sites + 1 FAI) :** **• Périmètre contractuel retenu : **Conformément au cahier des charges technique (page 2 du sujet), l'architecture interconnecte en étoile 4 sites opérationnels — Siège Yaoundé (60 utilisateurs, salle serveurs, DMZ), Agence Douala (90 utilisateurs), Agence Bafoussam (35 utilisateurs) et Agence Garoua (20 utilisateurs) — autour d'un routeur FAI simulant Internet. (La mention visuelle 'Kribi' figurant uniquement sur l'infographie illustrative de couverture est écartée au profit strict du cahier des charges technique). **• Topologie en étoile stricte : **Tout le trafic inter-agences transite obligatoirement par le routeur cœur du Siège à Yaoundé (R-SIEGE-YAOUNDE), garantissant un contrôle centralisé des flux financiers. |
| --- |

**02  ****Choix d'Architecture : Pare-Feu / DMZ et Option Bonus**

**2.1 Architecture du Pare-Feu et Protection de la DMZ dans Packet Tracer**

Le cahier des charges demande de représenter le pare-feu et de protéger la DMZ avec des ACL. Dans la maquette Packet Tracer, le routeur Cisco 2911 porte ce filtrage ; aucun ASA distinct n’est nécessaire.

- **Pare-Feu Périmétrique Intégré sur R-SIEGE-YAOUNDE (Cisco 2911) : **Le routeur cœur du Siège assure le routage inter-VLAN (Router-on-a-Stick) entre quatre zones de sécurité isolées : VLAN 10 (LAN Utilisateurs Siège), VLAN 20 (LAN Serveurs internes DNS/DHCP/Mail), VLAN 30 (Zone Démilitarisée — DMZ hébergeant le serveur Web intranet.cep.local) et VLAN 99 (Administration/Gestion SSH). Deux jeux d'ACL étendues (ACL_FILTER_AGENCES, ACL_DMZ_IN et ACL_DMZ_OUT) jouent le rôle de moteur de filtrage pare-feu entre les zones.

- **Représentation explicite sur MS Visio et Packet Tracer : **Sur le schéma MS Visio, un symbole Pare-Feu dédié est positionné à la frontière de la DMZ et des accès WAN/FAI, accompagné d'un schéma des flux autorisés/refusés. Dans Packet Tracer, la zone DMZ est visuellement encadrée en rouge/orange avec la mention « Zone DMZ protégée par Pare-Feu ACL sur R-SIEGE-YAOUNDE ».

**2.2 Justification de l'Option Bonus Retenue : Doublement de la Liaison Siège–Douala**

Le second lien WAN Siège–Douala protège le site qui regroupe 90 des 205 utilisateurs. Les routes flottantes (AD 120, contre 110 pour OSPF) reprennent le trafic routé après la perte du lien principal. Un second tunnel IPsec protège les mêmes flux internes, sous réserve de validation en recette.

**03  ****Plan d'Adressage VLSM Détaillé (Réseau 10.20.0.0/16 — Marge ≥ 25 %)**

Pour répondre à l'exigence d'économie d'adresses du Directeur Général tout en garantissant une marge de croissance minimale de 25 % sur les segments LAN, les sous-réseaux sont découpés par ordre décroissant de besoins (méthode VLSM) à partir de 10.20.0.0/16 :

| **Sous-réseau / Site** | **Besoin Initial** | **Besoin (+25%)** | **Adresse Réseau / CIDR** | **Masque Sous-réseau** | **Plage Hôtes Utilisables** | **Broadcast** |
| --- | --- | --- | --- | --- | --- | --- |
| **Douala — VLAN 10 (Utilisateurs)** | 90 | 113 | 10.20.0.0 /25 | 255.255.255.128 | 10.20.0.1 – 10.20.0.126 | 10.20.0.127 |
| **Siège Yaoundé — VLAN 10 (Users)** | 60 | 75 | 10.20.0.128 /25 | 255.255.255.128 | 10.20.0.129 – 10.20.0.254 | 10.20.0.255 |
| **Bafoussam — VLAN 10 (Utilisateurs)** | 35 | 44 | 10.20.1.0 /26 | 255.255.255.192 | 10.20.1.1 – 10.20.1.62 | 10.20.1.63 |
| **Garoua — VLAN 10 (Utilisateurs)** | 20 | 25 | 10.20.1.64 /27 | 255.255.255.224 | 10.20.1.65 – 10.20.1.94 | 10.20.1.95 |
| **Siège Yaoundé — VLAN 20 (Serveurs)** | 4 | 5 | 10.20.1.96 /28 | 255.255.255.240 | 10.20.1.97 – 10.20.1.110 | 10.20.1.111 |
| **Siège Yaoundé — VLAN 30 (DMZ)** | 2 | 3 | 10.20.1.112 /28 | 255.255.255.240 | 10.20.1.113 – 10.20.1.126 | 10.20.1.127 |
| **Siège — VLAN 99 (Gestion)** | 3 | 4 | 10.20.1.168 /29 | 255.255.255.248 | 10.20.1.169 – 10.20.1.174 | 10.20.1.175 |
| **Douala — VLAN 99 (Gestion)** | 3 | 4 | 10.20.1.176 /29 | 255.255.255.248 | 10.20.1.177 – 10.20.1.182 | 10.20.1.183 |
| **Bafoussam — VLAN 99 (Gestion)** | 3 | 4 | 10.20.1.184 /29 | 255.255.255.248 | 10.20.1.185 – 10.20.1.190 | 10.20.1.191 |
| **Garoua — VLAN 99 (Gestion)** | 3 | 4 | 10.20.1.192 /29 | 255.255.255.248 | 10.20.1.193 – 10.20.1.198 | 10.20.1.199 |
| **WAN 1 : Siège ↔ Douala (Principal)** | 2 | 2 | 10.20.1.144 /30 | 255.255.255.252 | 10.20.1.145 – 10.20.1.146 | 10.20.1.147 |
| **WAN 2 : Siège ↔ Bafoussam** | 2 | 2 | 10.20.1.148 /30 | 255.255.255.252 | 10.20.1.149 – 10.20.1.150 | 10.20.1.151 |
| **WAN 3 : Siège ↔ Garoua** | 2 | 2 | 10.20.1.152 /30 | 255.255.255.252 | 10.20.1.153 – 10.20.1.154 | 10.20.1.155 |
| **WAN 4 : Siège ↔ Routeur FAI** | 2 | 2 | 10.20.1.156 /30 | 255.255.255.252 | 10.20.1.157 – 10.20.1.158 | 10.20.1.159 |
| **WAN 5 [Bonus] : Siège ↔ Douala Sec.** | 2 | 2 | 10.20.1.160 /30 | 255.255.255.252 | 10.20.1.161 – 10.20.1.162 | 10.20.1.163 |

**3.1 Table Complète d'Attribution des Adresses IP par Équipement**

| **Équipement** | **Site** | **Interface / VLAN** | **Adresse IP / Masque** | **Passerelle / Remarque** |
| --- | --- | --- | --- | --- |
| **R-SIEGE-YAOUNDE** | Siège Yaoundé | Gig0/0.10 (VLAN 10) | 10.20.0.129 /25 | Passerelle Utilisateurs Siège |
| **R-SIEGE-YAOUNDE** | Siège Yaoundé | Gig0/0.20 (VLAN 20) | 10.20.1.97 /28 | Passerelle Salle Serveurs |
| **R-SIEGE-YAOUNDE** | Siège Yaoundé | Gig0/0.30 (VLAN 30) | 10.20.1.113 /28 | Passerelle DMZ (Protégée ACL Pare-feu) |
| **R-SIEGE-YAOUNDE** | Siège Yaoundé | Gig0/0.99 (VLAN 99) | 10.20.1.169 /29 | Passerelle Gestion / Management |
| **R-SIEGE-YAOUNDE** | Siège Yaoundé | Serial0/0/0 (DCE) | 10.20.1.145 /30 | WAN 1 vers R-DOUALA (S0/0/0) |
| **R-SIEGE-YAOUNDE** | Siège Yaoundé | Serial0/0/1 (DCE) | 10.20.1.149 /30 | WAN 2 vers R-BAFOUSSAM (S0/0/0) |
| **R-SIEGE-YAOUNDE** | Siège Yaoundé | Serial0/1/0 (DCE) | 10.20.1.153 /30 | WAN 3 vers R-GAROUA (S0/0/0) |
| **R-SIEGE-YAOUNDE** | Siège Yaoundé | GigabitEthernet0/1 | 10.20.1.157 /30 | WAN 4 vers R-FAI (Gig0/0) + PAT Overload |
| **R-SIEGE-YAOUNDE** | Siège Yaoundé | Serial0/1/1 (DCE) | 10.20.1.161 /30 | WAN 5 [Bonus] vers R-DOUALA (S0/0/1) |
| **R-DOUALA** | Agence Douala | Gig0/0.10 / Gig0/0.99 | 10.20.0.1 /25 │ 10.20.1.177 /29 | Passerelle Douala + ip helper-address |
| **R-DOUALA** | Agence Douala | Serial0/0/0 │ Serial0/0/1 | 10.20.1.146 │ .162 /30 | WAN 1 Principal + WAN 5 [Bonus] Secours |
| **R-BAFOUSSAM** | Agence Bafoussam | Gig0/0.10 / Gig0/0.99 | 10.20.1.1 /26 │ 10.20.1.185 /29 | Passerelle Bafoussam + ip helper-address |
| **R-BAFOUSSAM** | Agence Bafoussam | Serial0/0/0 (DTE) | 10.20.1.150 /30 | WAN 2 vers R-SIEGE-YAOUNDE |
| **R-GAROUA** | Agence Garoua | Gig0/0.10 / Gig0/0.99 | 10.20.1.65 /27 │ 10.20.1.193 /29 | Passerelle Garoua + ip helper-address |
| **R-GAROUA** | Agence Garoua | Serial0/0/0 (DTE) | 10.20.1.154 /30 | WAN 3 vers R-SIEGE-YAOUNDE |
| **R-FAI** | Internet (FAI) | Gig0/0 │ Gig0/1 | 10.20.1.158/30 │ 200.100.50.1/24 | Simule l'opérateur Internet |
| **SRV-PUBLIC-FAI** | Internet (FAI) | FastEthernet0 | 200.100.50.10 /24 | GW: 200.100.50.1 (Serveur public test) |
| **SRV-DNS** | Siège (VLAN 20) | FastEthernet0 | 10.20.1.98 /28 | GW: 10.20.1.97 (Zone cep.local) |
| **SRV-DHCP** | Siège (VLAN 20) | FastEthernet0 | 10.20.1.99 /28 | GW: 10.20.1.97 (4 pools DHCP sites) |
| **SRV-MAIL** | Siège (VLAN 20) | FastEthernet0 | 10.20.1.100 /28 | GW: 10.20.1.97 (mail.cep.local SMTP/POP3) |
| **SRV-WEB-DMZ** | Siège (VLAN 30) | FastEthernet0 | 10.20.1.114 /28 | GW: 10.20.1.113 (intranet.cep.local) |
| **VM-LINUX-HTTPS** | Labo Linux séparé | eth0 | 127.0.0.1 (test local) | Apache2 + OpenSSL + Wireshark (J3/J4) |
| **SW-SIEGE / DLA / BAF / GAR** | 4 Sites | SVI VLAN 99 | .170 / .178 / .186 / .194 (/29) | Switches 2960 administrés en SSH v2 |

**04  ****Planification des Ressources Humaines (6 Étudiants), Matérielles ****&**** Logicielles**

Conformément aux consignes d'organisation pour un groupe de 6 étudiants, le rôle 1 a été scindé afin de séparer le pilotage projet (planification Gantt) de l'assurance qualité (documentation, cahier de recette et support PowerPoint) :

| **N°** | **Rôle Projet (Groupe de 6)** | **Périmètre de Responsabilité ****&**** Livrables** | **Jours Clés** |
| --- | --- | --- | --- |
| **Roseline Bolongosha** | Chef de projet & Planification | Cadrage, répartition des tâches, suivi des jalons, GanttProject (prévisionnel et réel), analyse des écarts. | J1 à J5 |
| **Alfredo Isasole** | Architecte réseau & Adressage | Plan VLSM 10.20.0.0/16, topologie MS Visio, câblage Packet Tracer, VLANs (10, 20, 30, 99), Trunks, DHCP centralisé & relais. | J1, J2, J5 |
| **E.Merdi Tshinyama** | Ingénieur Routage & Bonus | Configuration OSPF Area 0, justification vs RIP/EIGRP, propagation route par défaut FAI, Bonus double lien flottant Siège–Douala. | J2, J3, J5 |
| **Wivine Mukendi** | Ingénieur Sécurité Réseau | Durcissement SSH v2, ACL étendues (restriction agences + protection DMZ), PAT Overload, Tunnel VPN IPsec Siège–Douala. | J3, J5 |
| **Joie Mphoko** | Ingénieur Services & Couches Hautes | Serveurs Packet Tracer (DNS cep.local, Web DMZ, Messagerie), VM Linux Apache2 + OpenSSL HTTPS, captures Wireshark HTTP/HTTPS. | J3, J4, J5 |
| **Edi Tutonda** | Responsable Documentation & Recette | Exécution et preuves du cahier de recette, rédaction du rapport final (.docx), compilation archive (.zip), support PowerPoint (20 slides max). | J1, J4, J5 |

| **Catégorie** | **Ressources Prévues** | **Usage Technique dans le Projet CEP** |
| --- | --- | --- |
| **Matériel Réseau (Simulé)** | 5 Routeurs Cisco 2911 (avec cartes HWIC-2T), 4 Switches Cisco 2960-24TT, 4 Serveurs PT, 8+ PC clients. | Maquette complète de l'interconnexion en étoile des 4 sites CEP et du routeur FAI dans Cisco Packet Tracer 8.x. |
| **Système ****&**** Virtualisation** | 1 Machine Virtuelle Linux (Debian 12 ou Ubuntu 22.04 LTS — 1 vCPU, 1 Go RAM, 10 Go disque). | Déploiement d'Apache2 avec certificat TLS OpenSSL pour intranet.cep.local et analyse de trames HTTP/HTTPS. |
| **Outils Logiciels** | Cisco Packet Tracer 8.x, MS Visio (ou draw.io), GanttProject, Wireshark / tshark, MS Word & PowerPoint. | Simulation réseau, schémas d'architecture, diagrammes de Gantt, capture protocolaire et livrables finaux. |

UCAC-ICAM • Livrable Projet Réseau & Couches Hautes • Page  /