# Guide de montage Packet Tracer — Réseau CEP (architecte réseau & adressage)

Sources : `Guide_Jour1_CEP.md`, `Guide_Jour2_CEP.md`, `Livrable_Jour1_CEP.md`, `Livrable_Jour2_CEP.md`.
Scripts IOS : dossier `configs/` (un fichier par équipement, à coller dans l'onglet **CLI**).
Périmètre de ces scripts : adressage de base, VLAN, trunks, ports access, SVI VLAN 99, sous-interfaces dot1Q, `ip helper-address`.
**Hors périmètre** (autres rôles) : OSPF, route par défaut, ACL, PAT, SSH, VPN, route flottante du bonus.

---

## 1. Équipements à placer et leurs noms

| Type | Nom exact | Modèle |
|---|---|---|
| Routeur | `R-SIEGE-YAOUNDE` | Cisco 2911 |
| Routeur | `R-DOUALA` | Cisco 2911 |
| Routeur | `R-BAFOUSSAM` | Cisco 2911 |
| Routeur | `R-GAROUA` | Cisco 2911 |
| Routeur | `R-FAI` | Cisco 2911 |
| Switch | `SW-SIEGE-YAOUNDE` | Cisco 2960-24TT |
| Switch | `SW-DOUALA` | Cisco 2960-24TT |
| Switch | `SW-BAFOUSSAM` | Cisco 2960-24TT |
| Switch | `SW-GAROUA` | Cisco 2960-24TT |
| Serveur | `SRV-DNS`, `SRV-DHCP`, `SRV-MAIL` (Siège, VLAN 20) | Server-PT |
| Serveur | `SRV-WEB-DMZ` (Siège, VLAN 30) | Server-PT |
| Serveur | `SRV-PUBLIC-FAI` (Internet) | Server-PT |
| PC | 1 par site au minimum pour le test DHCP : `PC-SIEGE1`, `PC-DOUALA1`, `PC-BAFOUSSAM1`, `PC-GAROUA1` | PC-PT |

Le nom du **hostname IOS** est celui du tableau (les fichiers de `configs/` le posent). Renommez aussi l'étiquette de l'icône dans Packet Tracer. Les noms de PC sont une proposition : les guides ne les fixent pas (« 8+ PC clients »).

## 2. Cartes HWIC-2T (routeur **éteint** : Physical → interrupteur, insérer, rallumer)

| Routeur | Cartes HWIC-2T | Interfaces série obtenues |
|---|---|---|
| R-SIEGE-YAOUNDE | **2** (slot 0 et slot 1) | S0/0/0, S0/0/1, S0/1/0, S0/1/1 |
| R-DOUALA | **1** (slot 0) | S0/0/0 (principal), S0/0/1 (secours bonus) |
| R-BAFOUSSAM | **1** (slot 0) | S0/0/0 |
| R-GAROUA | **1** (slot 0) | S0/0/0 |
| R-FAI | **aucune** | ports intégrés Gig0/0 et Gig0/1 seulement |

## 3. Câblage (table 2.1)

Pour les liaisons série, **cliquer d'abord sur R-SIEGE-YAOUNDE** : il devient le côté DCE, d'où le `clock rate` uniquement sur ses interfaces série.

| Liaison | Équipement A (interface) | Câble | Équipement B (interface) | Sous-réseau |
|---|---|---|---|---|
| LAN Siège (trunk) | R-SIEGE-YAOUNDE Gig0/0 | Cuivre droit | SW-SIEGE-YAOUNDE Gig0/1 | VLAN 10, 20, 30, 99 |
| LAN Douala (trunk) | R-DOUALA Gig0/0 | Cuivre droit | SW-DOUALA Gig0/1 | VLAN 10, 99 |
| LAN Bafoussam (trunk) | R-BAFOUSSAM Gig0/0 | Cuivre droit | SW-BAFOUSSAM Gig0/1 | VLAN 10, 99 |
| LAN Garoua (trunk) | R-GAROUA Gig0/0 | Cuivre droit | SW-GAROUA Gig0/1 | VLAN 10, 99 |
| WAN 1 Siège ↔ Douala | R-SIEGE-YAOUNDE S0/0/0 | Série DCE | R-DOUALA S0/0/0 | 10.20.1.144/30 |
| WAN 2 Siège ↔ Bafoussam | R-SIEGE-YAOUNDE S0/0/1 | Série DCE | R-BAFOUSSAM S0/0/0 | 10.20.1.148/30 |
| WAN 3 Siège ↔ Garoua | R-SIEGE-YAOUNDE S0/1/0 | Série DCE | R-GAROUA S0/0/0 | 10.20.1.152/30 |
| WAN 4 Siège ↔ FAI | R-SIEGE-YAOUNDE Gig0/1 | Cuivre croisé | R-FAI Gig0/0 | 10.20.1.156/30 |
| WAN 5 (bonus) Douala secours | R-SIEGE-YAOUNDE S0/1/1 | Série DCE | R-DOUALA S0/0/1 | 10.20.1.160/30 |
| LAN public FAI | R-FAI Gig0/1 | Cuivre croisé | SRV-PUBLIC-FAI Fa0 | 200.100.50.0/24 |

Raccordement des serveurs et PC aux switchs (**hors table 2.1**, déduit des plages de ports du Jour 2) :

| Équipement | Switch / port | VLAN |
|---|---|---|
| SRV-DHCP | SW-SIEGE-YAOUNDE **Fa0/12** (imposé par le guide J2) | 20 |
| SRV-DNS | SW-SIEGE-YAOUNDE Fa0/11 (choix libre dans Fa0/11-15) | 20 |
| SRV-MAIL | SW-SIEGE-YAOUNDE Fa0/13 (choix libre dans Fa0/11-15) | 20 |
| SRV-WEB-DMZ | SW-SIEGE-YAOUNDE Fa0/16 (choix libre dans Fa0/16-20) | 30 |
| PC-SIEGE1 | SW-SIEGE-YAOUNDE Fa0/1 | 10 |
| PC-DOUALA1 / PC-BAFOUSSAM1 / PC-GAROUA1 | SW du site, Fa0/1 | 10 |

Câbles de ces raccordements : cuivre droit (PC/serveur ↔ switch).

## 4. IP fixes des serveurs

| Serveur | Adresse / masque | Passerelle | DNS | Site / VLAN |
|---|---|---|---|---|
| SRV-DNS | 10.20.1.98 / 255.255.255.240 | 10.20.1.97 | 10.20.1.98 | Siège, VLAN 20 |
| SRV-DHCP | 10.20.1.99 / 255.255.255.240 | 10.20.1.97 | 10.20.1.98 | Siège, VLAN 20 |
| SRV-MAIL | 10.20.1.100 / 255.255.255.240 | 10.20.1.97 | 10.20.1.98 | Siège, VLAN 20 |
| SRV-WEB-DMZ | 10.20.1.114 / 255.255.255.240 | 10.20.1.113 | 10.20.1.98 | Siège, VLAN 30 |
| SRV-PUBLIC-FAI | 200.100.50.10 / 255.255.255.0 | 200.100.50.1 | — | Internet |

(Le DNS 10.20.1.98 sur SRV-MAIL, SRV-WEB-DMZ et SRV-DHCP : seul SRV-DHCP l'a dans le guide J2 ; les autres sont le choix logique.)

## 5. Les 4 pools DHCP (à créer sur SRV-DHCP : Services → DHCP → Service **On**)

Serveur unique au Siège, un pool par site. Le relais `ip helper-address 10.20.1.99` est déjà sur la sous-interface VLAN 10 des 4 routeurs ; le champ GIADDR sélectionne le pool. Dans l'interface Packet Tracer, remplacer le pool par défaut `serverPool` (**Save**) ou le supprimer, puis **Add** pour les autres.

| Pool | Passerelle | DNS | Start IP | Masque | Max users | Plage servie |
|---|---|---|---|---|---|---|
| POOL_SIEGE | 10.20.0.129 | 10.20.1.98 | 10.20.0.135 | 255.255.255.128 | 115 | .135 → .249 |
| POOL_DOUALA | 10.20.0.1 | 10.20.1.98 | 10.20.0.10 | 255.255.255.128 | 115 | .10 → .124 |
| POOL_BAFOUSSAM | 10.20.1.1 | 10.20.1.98 | 10.20.1.10 | 255.255.255.192 | 50 | 10.20.1.10 → .59 |
| POOL_GAROUA | 10.20.1.65 | 10.20.1.98 | 10.20.1.70 | 255.255.255.224 | 25 | 10.20.1.70 → .94 |

Vérifié : chaque plage reste dans les hôtes utilisables de son sous-réseau (Garoua s'arrête exactement sur .94, dernier hôte du /27).

## 6. Tests

Ordre conseillé : coller les 9 scripts → câbler/vérifier → configurer les serveurs → tests.

### 6.1 Ping depuis R-SIEGE-YAOUNDE

| Cible | Rôle | Prérequis |
|---|---|---|
| 10.20.1.146 | R-DOUALA S0/0/0 (WAN 1) | aucun |
| 10.20.1.162 | R-DOUALA S0/0/1 (WAN 5) | aucun |
| 10.20.1.150 | R-BAFOUSSAM S0/0/0 | aucun |
| 10.20.1.154 | R-GAROUA S0/0/0 | aucun |
| 10.20.1.158 | R-FAI Gig0/0 | aucun |
| 10.20.1.170 | SVI VLAN 99 de SW-SIEGE-YAOUNDE | trunk OK |
| 10.20.1.98 / .99 / .100 / .114 | SRV-DNS / SRV-DHCP / SRV-MAIL / SRV-WEB-DMZ | serveurs configurés |
| 10.20.0.1, 10.20.1.1, 10.20.1.65, 10.20.1.178 / .186 / .194 | passerelles et SVI des agences | **OSPF** (rôle routage) |

Les 8 premières lignes doivent répondre à 100 % dès la fin de ce périmètre. La dernière ligne échouera tant qu'OSPF n'est pas en place : ce n'est pas une erreur d'adressage.

### 6.2 `show vlan brief` (sur chaque switch)

| Switch | VLAN attendus | Ports |
|---|---|---|
| SW-SIEGE-YAOUNDE | 10 UTILISATEURS_SIEGE, 20 SALLE_SERVEURS, 30 DMZ_INTRANET, 99 GESTION_ADMIN | Fa0/1-10 → 10 ; Fa0/11-15 → 20 ; Fa0/16-20 → 30 ; Fa0/21-24 → 99 |
| SW-DOUALA | 10 UTILISATEURS_DOUALA, 99 GESTION_DOUALA | Fa0/1-20 → 10 ; Fa0/21-24 → 99 |
| SW-BAFOUSSAM | 10 UTILISATEURS_BAFOUSSAM, 99 GESTION_BAFOUSSAM | idem |
| SW-GAROUA | 10 UTILISATEURS_GAROUA, 99 GESTION_GAROUA | idem |

Gig0/1 n'apparaît pas dans cette sortie (port trunk) ; c'est normal.

### 6.3 `show interfaces trunk` (sur chaque switch)

Gig0/1 en mode `on`, encapsulation `802.1q`, statut `trunking`. VLAN autorisés : `10,20,30,99` au Siège, `10,99` dans les agences.

### 6.4 PC en DHCP (Desktop → IP Configuration → DHCP)

| PC | Adresse attendue (1er bail) | Masque | Passerelle | DNS | Remarque |
|---|---|---|---|---|---|
| PC-SIEGE1 | 10.20.0.135 | 255.255.255.128 | 10.20.0.129 | 10.20.1.98 | marche **sans OSPF** (SRV-DHCP est sur le même routeur) |
| PC-DOUALA1 | 10.20.0.10 | 255.255.255.128 | 10.20.0.1 | 10.20.1.98 | nécessite OSPF |
| PC-BAFOUSSAM1 | 10.20.1.10 | 255.255.255.192 | 10.20.1.1 | 10.20.1.98 | nécessite OSPF |
| PC-GAROUA1 | 10.20.1.70 | 255.255.255.224 | 10.20.1.65 | 10.20.1.98 | nécessite OSPF |

Pour les agences, la demande part en relais vers 10.20.1.99 et la réponse revient vers l'IP de la sous-interface : il faut donc un routage dans les deux sens entre le Siège et l'agence. Si le PC reste en `169.254.x.x` alors que le Siège fonctionne, vérifier d'abord `show ip route` sur R-SIEGE-YAOUNDE et sur le routeur de l'agence.

## 7. Points d'attention relevés dans les documents du groupe (non modifiés)

1. **Nombre de serveurs** : `Livrable_Jour1` annonce « 4 Serveurs PT » mais en liste 5 (DNS, DHCP, MAIL, WEB-DMZ, PUBLIC-FAI). Ce guide en place 5.
2. **WAN 5 absent d'OSPF** : dans le script OSPF du Jour 2, le réseau 10.20.1.160/30 n'est annoncé ni sur R-SIEGE-YAOUNDE ni sur R-DOUALA (cohérent avec la route flottante prévue au Jour 3, à confirmer avec le rôle routage).
3. **Sécurité de gestion** : SSH v2, `enable secret` et utilisateur `admin_cep` sont maintenant inclus dans les scripts (Jour 3).
4. **Remise à zéro** : si vous recollez un script sur un équipement déjà configuré, passez par `erase startup-config` puis `reload`, sinon d'anciennes lignes subsistent.
5. **Coller dans la CLI** : Packet Tracer perd parfois des caractères sur les longs collages ; si une commande est rejetée, coller le script par blocs de 20 à 30 lignes.

## 8. État de la maquette (15/12/2026)

La maquette `CEP_Topologie.pkt` est construite et configurée : Jour 1, Jour 2 et Jour 3 (SSH, ACL, DMZ, PAT, VPN, bonus), plus les serveurs. Les scripts de `configs/` contiennent désormais la configuration complète, avec deux corrections imposées par Packet Tracer :

- pas de ligne ` mode tunnel` (ni du ` exit` qui la suit) sous `crypto ipsec transform-set` ;
- pas de mot-clé `log` en fin de ligne `deny` des ACL.

Avec la ligne `deny` d'`ACL_FILTER_AGENCES`, le ping du point 6.1 vers les agences échoue désormais (c'est l'effet voulu de l'ACL). Pour le rejouer, voir le point 7 de « Problèmes rencontrés » dans `docs/journal_taches.md`.

- Configurations réelles exportées : `docs/running-config/`
- Sorties de test : `docs/tests/`
- Détail des tâches, résultats et contournements : `docs/journal_taches.md`

## ACL en sortie au Siège (ajout du 17/12)

Le trafic déchiffré du VPN ne repasse pas par `ACL_FILTER_AGENCES`. `ACL_LAN_OUT` (Gig0/0.10) et `ACL_SRV_OUT` (Gig0/0.20) filtrent en sortie ; elles sont dans `configs/R-SIEGE-YAOUNDE.txt`. Vérification : `ping 10.20.0.135` depuis PC-DOUALA1 doit répondre « Destination host unreachable ».
