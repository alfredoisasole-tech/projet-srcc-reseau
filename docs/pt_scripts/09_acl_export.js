// Projet CEP - Etape 9 : correctif ACL (sans "log") + export des running-config et des sorties de test dans docs/
function log(m){try{dprint(m+"\n");}catch(e){}}
var net=ipc.network();var fm=ipc.systemFileManager();
var BASE="C:/Users/user/OneDrive/Documents/Projet Reseaux X2/docs/";
function ans(c){for(var t=0;t<3;t++){var p=c.getPrompt();if(p.indexOf("Password")>=0)c.enterCommand("cep123");else if(p.indexOf("yes/no")>=0)c.enterCommand("yes");else if(p.indexOf("confirm")>=0)c.enterCommand("");else return;}}
function prep(c){c.enterCommand("");ans(c);var p=c.getPrompt();if(p.indexOf(")#")>=0)c.enterCommand("end");else if(p.indexOf(">")>=0){c.enterCommand("enable");ans(c);}c.enterCommand("terminal length 0");}
function cmd(c,k){var b=c.getOutput().length;c.enterCommand(k);for(var g=0;g<300;g++){if(/--More-- *$/.test(c.getOutput()))c.enterCommand(" ");else break;}return c.getOutput().substring(b).replace(/ ?--More-- ?/g,"");}
var SW=["SW-SIEGE-YAOUNDE","SW-DOUALA","SW-BAFOUSSAM","SW-GAROUA"];
var RT=["R-SIEGE-YAOUNDE","R-DOUALA","R-BAFOUSSAM","R-GAROUA","R-FAI"];
var T={"SW":["show vlan brief","show interfaces trunk","show ip interface brief"],
"RT":["show ip interface brief","show ip ospf neighbor","show ip route","show ip protocols"],
"R-SIEGE-YAOUNDE":["show access-lists","show ip nat translations","show ip nat statistics","show crypto isakmp sa","show crypto ipsec sa","show ip ssh","show version"],
"R-DOUALA":["show crypto isakmp sa","show crypto ipsec sa","show version"]};
function dump(n,tests){var c=net.getDevice(n).getCommandLine();prep(c);
var rc=cmd(c,"show running-config");fm.writePlainTextToFile(BASE+"running-config/"+n+".txt",rc);
var out="";for(var i=0;i<tests.length;i++)out+=cmd(c,tests[i])+"\n";
fm.writePlainTextToFile(BASE+"tests/"+n+".txt",out);log("OK "+n+" : config "+rc.length+" car., tests "+out.length+" car.");}
var cs=net.getDevice("R-SIEGE-YAOUNDE").getCommandLine();prep(cs);
var FX=["configure terminal","ip access-list extended ACL_FILTER_AGENCES"," 155 deny ip 10.20.0.0 0.0.255.255 10.20.0.0 0.0.255.255"," exit","ip access-list extended ACL_DMZ_OUT"," 40 deny ip any any"," exit","ip access-list extended ACL_DMZ_IN"," 25 deny ip 10.20.1.112 0.0.0.15 10.20.0.0 0.0.255.255"," exit","end","write memory"];
for(var f=0;f<FX.length;f++){cs.enterCommand(FX[f]);ans(cs);}log("ACL corrigees : "+cs.getPrompt());
for(var i=0;i<SW.length;i++)dump(SW[i],T.SW);
for(var j=0;j<RT.length;j++)dump(RT[j],T.RT.concat(T[RT[j]]||[]));
log("=== Etape 9 terminee ===");
