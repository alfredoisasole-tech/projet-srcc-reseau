// ============================================================================
// Projet CEP - Etape 1 : construction de la topologie dans Packet Tracer 9
// A lancer via Extensions > Scripting > New PT Script Module > onglet Script Engine > Run File
// Cree : 5 routeurs 2911, 4 switchs 2960-24TT, 5 serveurs, 9 PC (2 par site minimum), cartes HWIC-2T, cables (table 2.1)
// Les messages de suivi s'affichent dans la fenetre Debug du module de script.
// ============================================================================
function log(m) { try { dprint(m + "\n"); } catch (e) {} }

var lw = ipc.appWindow().getActiveWorkspace().getLogicalWorkspace();
var net = ipc.network();

// Types d'equipement (constantes de l'API) : routeur 0, switch 1, PC 8, serveur 9
var T_ROUTER = 0, T_SWITCH = 1, T_PC = 8, T_SERVER = 9;
// Types de cable : droit 8100, croise 8101, serie 8106
var C_STRAIGHT = 8100, C_CROSS = 8101, C_SERIAL = 8106;

var DEVICES = [
  // nom, type, modele, x, y
  ["R-SIEGE-YAOUNDE", T_ROUTER, "2911", 500, 300],
  ["R-DOUALA",        T_ROUTER, "2911", 250, 300],
  ["R-BAFOUSSAM",     T_ROUTER, "2911", 750, 150],
  ["R-GAROUA",        T_ROUTER, "2911", 750, 450],
  ["R-FAI",           T_ROUTER, "2911", 400, 110],
  ["SW-SIEGE-YAOUNDE", T_SWITCH, "2960-24TT", 500, 450],
  ["SW-DOUALA",       T_SWITCH, "2960-24TT", 120, 300],
  ["SW-BAFOUSSAM",    T_SWITCH, "2960-24TT", 900, 150],
  ["SW-GAROUA",       T_SWITCH, "2960-24TT", 900, 450],
  ["SRV-PUBLIC-FAI",  T_SERVER, "Server-PT", 220, 110],
  ["SRV-DNS",         T_SERVER, "Server-PT", 300, 580],
  ["SRV-DHCP",        T_SERVER, "Server-PT", 380, 580],
  ["SRV-MAIL",        T_SERVER, "Server-PT", 460, 580],
  ["SRV-WEB-DMZ",     T_SERVER, "Server-PT", 540, 580],
  ["PC-SIEGE1",       T_PC, "PC-PT", 620, 580],
  ["PC-ADMIN",        T_PC, "PC-PT", 700, 580],
  ["PC-DOUALA1",      T_PC, "PC-PT", 60, 400],
  ["PC-BAFOUSSAM1",   T_PC, "PC-PT", 1000, 150],
  ["PC-GAROUA1",      T_PC, "PC-PT", 1000, 450],
  ["PC-DOUALA2",      T_PC, "PC-PT", 160, 420],
  ["PC-BAFOUSSAM2",   T_PC, "PC-PT", 1000, 230],
  ["PC-GAROUA2",      T_PC, "PC-PT", 1000, 530]
];

// 1. Creation et renommage
for (var i = 0; i < DEVICES.length; i++) {
  var d = DEVICES[i];
  var auto = lw.addDevice(d[1], d[2], d[3], d[4]);
  var dev = net.getDevice(auto);
  if (dev) { dev.setName(d[0]); log("OK  " + auto + " -> " + d[0]); }
  else { log("ERREUR creation " + d[0] + " (retour: " + auto + ")"); }
}

// 2. Cartes HWIC-2T (equipement eteint pendant l'insertion)
function portsOf(dev) {
  var n = dev.getPortCount(), s = [];
  for (var k = 0; k < n; k++) s.push(dev.getPortAt(k).getName());
  return s.join(", ");
}
function addHwic(name, count) {
  var dev = net.getDevice(name);
  dev.setPower(false);
  var added = 0;
  for (var slot = 0; slot < 4 && added < count; slot++) {
    var before = dev.getPortCount();
    try { dev.getRootModule().addModuleAt("HWIC-2T", slot); } catch (e) { log("  exception slot " + slot + " : " + e); }
    if (dev.getPortCount() > before) { added++; log("  HWIC-2T inseree dans le slot " + slot); }
  }
  dev.setPower(true);
  log(name + " : " + added + "/" + count + " carte(s). Ports : " + portsOf(dev));
}
addHwic("R-SIEGE-YAOUNDE", 2);
addHwic("R-DOUALA", 1);
addHwic("R-BAFOUSSAM", 1);
addHwic("R-GAROUA", 1);
log("R-FAI (aucune carte). Ports : " + portsOf(net.getDevice("R-FAI")));

// 3. Cablage (table 2.1). Pour les liaisons serie, le 1er equipement est le cote DCE.
var LINKS = [
  ["R-SIEGE-YAOUNDE", "GigabitEthernet0/0", "SW-SIEGE-YAOUNDE", "GigabitEthernet0/1", C_STRAIGHT],
  ["R-DOUALA",        "GigabitEthernet0/0", "SW-DOUALA",        "GigabitEthernet0/1", C_STRAIGHT],
  ["R-BAFOUSSAM",     "GigabitEthernet0/0", "SW-BAFOUSSAM",     "GigabitEthernet0/1", C_STRAIGHT],
  ["R-GAROUA",        "GigabitEthernet0/0", "SW-GAROUA",        "GigabitEthernet0/1", C_STRAIGHT],
  ["R-SIEGE-YAOUNDE", "Serial0/0/0", "R-DOUALA",    "Serial0/0/0", C_SERIAL],
  ["R-SIEGE-YAOUNDE", "Serial0/0/1", "R-BAFOUSSAM", "Serial0/0/0", C_SERIAL],
  ["R-SIEGE-YAOUNDE", "Serial0/1/0", "R-GAROUA",    "Serial0/0/0", C_SERIAL],
  ["R-SIEGE-YAOUNDE", "Serial0/1/1", "R-DOUALA",    "Serial0/0/1", C_SERIAL],
  ["R-SIEGE-YAOUNDE", "GigabitEthernet0/1", "R-FAI", "GigabitEthernet0/0", C_CROSS],
  ["R-FAI", "GigabitEthernet0/1", "SRV-PUBLIC-FAI", "FastEthernet0", C_CROSS],
  ["SRV-DNS",     "FastEthernet0", "SW-SIEGE-YAOUNDE", "FastEthernet0/11", C_STRAIGHT],
  ["SRV-DHCP",    "FastEthernet0", "SW-SIEGE-YAOUNDE", "FastEthernet0/12", C_STRAIGHT],
  ["SRV-MAIL",    "FastEthernet0", "SW-SIEGE-YAOUNDE", "FastEthernet0/13", C_STRAIGHT],
  ["SRV-WEB-DMZ", "FastEthernet0", "SW-SIEGE-YAOUNDE", "FastEthernet0/16", C_STRAIGHT],
  ["PC-SIEGE1",   "FastEthernet0", "SW-SIEGE-YAOUNDE", "FastEthernet0/1",  C_STRAIGHT],
  ["PC-ADMIN",    "FastEthernet0", "SW-SIEGE-YAOUNDE", "FastEthernet0/21", C_STRAIGHT],
  ["PC-DOUALA1",    "FastEthernet0", "SW-DOUALA",    "FastEthernet0/1", C_STRAIGHT],
  ["PC-BAFOUSSAM1", "FastEthernet0", "SW-BAFOUSSAM", "FastEthernet0/1", C_STRAIGHT],
  ["PC-GAROUA1",    "FastEthernet0", "SW-GAROUA",    "FastEthernet0/1", C_STRAIGHT],
  ["PC-DOUALA2",    "FastEthernet0", "SW-DOUALA",    "FastEthernet0/2", C_STRAIGHT],
  ["PC-BAFOUSSAM2", "FastEthernet0", "SW-BAFOUSSAM", "FastEthernet0/2", C_STRAIGHT],
  ["PC-GAROUA2",    "FastEthernet0", "SW-GAROUA",    "FastEthernet0/2", C_STRAIGHT]
];
for (var j = 0; j < LINKS.length; j++) {
  var l = LINKS[j], ok = false;
  try { ok = lw.createLink(l[0], l[1], l[2], l[3], l[4]); } catch (e) { log("  exception : " + e); }
  log((ok ? "OK  " : "ERREUR ") + "lien " + l[0] + " " + l[1] + " <-> " + l[2] + " " + l[3]);
}

// 4. Adressage IP statique des serveurs et du PC de gestion ; DHCP sur les autres PC
function setIp(name, ip, mask, gw, dns) {
  var p = net.getDevice(name).getPort("FastEthernet0");
  p.setIpSubnetMask(ip, mask);
  p.setDefaultGateway(gw);
  p.setDnsServerIp(dns);
  log("IP " + name + " " + ip + " " + mask + " gw " + gw + " dns " + dns);
}
setIp("SRV-DNS",     "10.20.1.98",  "255.255.255.240", "10.20.1.97",  "10.20.1.98");
setIp("SRV-DHCP",    "10.20.1.99",  "255.255.255.240", "10.20.1.97",  "10.20.1.98");
setIp("SRV-MAIL",    "10.20.1.100", "255.255.255.240", "10.20.1.97",  "10.20.1.98");
setIp("SRV-WEB-DMZ", "10.20.1.114", "255.255.255.240", "10.20.1.113", "10.20.1.98");
setIp("SRV-PUBLIC-FAI", "200.100.50.10", "255.255.255.0", "200.100.50.1", "10.20.1.98");
setIp("PC-ADMIN", "10.20.1.171", "255.255.255.248", "10.20.1.169", "10.20.1.98");
var dhcpPcs = ["PC-SIEGE1", "PC-DOUALA1", "PC-BAFOUSSAM1", "PC-GAROUA1", "PC-DOUALA2", "PC-BAFOUSSAM2", "PC-GAROUA2"];
for (var m = 0; m < dhcpPcs.length; m++) {
  try { net.getDevice(dhcpPcs[m]).getPort("FastEthernet0").setDhcpClientFlag(true); log("DHCP active sur " + dhcpPcs[m]); }
  catch (e) { log("ERREUR DHCP " + dhcpPcs[m] + " : " + e); }
}
log("=== Etape 1 terminee ===");
