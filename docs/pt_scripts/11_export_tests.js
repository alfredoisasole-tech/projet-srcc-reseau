// Projet CEP - Etape 11 : export des sorties de test (apres trafic DHCP/HTTP/VPN/PAT) dans docs/tests/
function log(m){try{dprint(m+"\n");}catch(e){}}
var net=ipc.network();var fm=ipc.systemFileManager();
var BASE="C:/Users/user/OneDrive/Documents/Projet Reseaux X2/docs/tests/";
function ans(c){for(var t=0;t<3;t++){var p=c.getPrompt();if(p.indexOf("Password")>=0)c.enterCommand("cep123");else if(p.indexOf("yes/no")>=0)c.enterCommand("yes");else if(p.indexOf("confirm")>=0)c.enterCommand("");else return;}}
function prep(c){c.enterCommand("");ans(c);var p=c.getPrompt();if(p.indexOf(")#")>=0)c.enterCommand("end");else if(p.indexOf(">")>=0){c.enterCommand("enable");ans(c);}}
function cmd(c,k){var b=c.getOutput().length;c.enterCommand(k);for(var g=0;g<300;g++){if(/--More-- *$/.test(c.getOutput()))c.enterCommand(" ");else break;}return c.getOutput().substring(b).replace(/ ?--More-- ?/g,"");}
var T={"SW-SIEGE-YAOUNDE":["show vlan brief","show interfaces trunk","show ip interface brief"],"SW-DOUALA":["show vlan brief","show interfaces trunk","show ip interface brief"],"SW-BAFOUSSAM":["show vlan brief","show interfaces trunk","show ip interface brief"],"SW-GAROUA":["show vlan brief","show interfaces trunk","show ip interface brief"],
"R-SIEGE-YAOUNDE":["show ip interface brief","show ip ospf neighbor","show ip route","show access-lists","show ip nat translations","show ip nat statistics","show crypto isakmp sa","show crypto ipsec sa","show ip ssh"],
"R-DOUALA":["show ip interface brief","show ip ospf neighbor","show ip route","show crypto isakmp sa","show crypto ipsec sa"],
"R-BAFOUSSAM":["show ip interface brief","show ip ospf neighbor","show ip route"],"R-GAROUA":["show ip interface brief","show ip ospf neighbor","show ip route"],"R-FAI":["show ip interface brief","show ip route"]};
for(var n in T){var c=net.getDevice(n).getCommandLine();prep(c);var out="";for(var i=0;i<T[n].length;i++)out+=cmd(c,T[n][i])+"\n";fm.writePlainTextToFile(BASE+n+".txt",out);log("OK "+n+" : "+out.length+" car.");}
log("=== Etape 11 terminee ===");
