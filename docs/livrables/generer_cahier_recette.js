// Genere le cahier de recette CEP (Word) avec les preuves integrees.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, HeadingLevel,
  AlignmentType, WidthType, ShadingType, BorderStyle, PageBreak, Header, Footer, PageNumber,
} = require("docx");

const ROOT = process.argv[2];
const OUT = process.argv[3];
const T = (p) => path.join(ROOT, p);

const FONT = "Arial";
const border = { style: BorderStyle.SINGLE, size: 4, color: "A6A6A6" };
const borders = { top: border, bottom: border, left: border, right: border };

function p(text, opts = {}) {
  return new Paragraph({ spacing: { after: 80 }, ...opts.para, children: [new TextRun({ text, font: FONT, size: opts.size || 20, bold: opts.bold, color: opts.color })] });
}
function cell(text, w, opts = {}) {
  return new TableCell({
    borders, width: { size: w, type: WidthType.DXA },
    shading: opts.fill ? { fill: opts.fill, type: ShadingType.CLEAR, color: "auto" } : undefined,
    margins: { top: 60, bottom: 60, left: 90, right: 90 },
    children: String(text).split("\n").map((t) => new Paragraph({ children: [new TextRun({ text: t, font: FONT, size: opts.size || 17, bold: opts.bold, color: opts.color })] })),
  });
}
function img(file, widthPx) {
  const f = T(file);
  const buf = fs.readFileSync(f);
  // dimensions lues dans l'en-tete (png ou jpg)
  let w, h;
  if (buf[0] === 0x89) { w = buf.readUInt32BE(16); h = buf.readUInt32BE(20); }
  else {
    let i = 2;
    while (i < buf.length) {
      const m = buf[i + 1], len = buf.readUInt16BE(i + 2);
      if (m >= 0xc0 && m <= 0xc3) { h = buf.readUInt16BE(i + 5); w = buf.readUInt16BE(i + 7); break; }
      i += 2 + len;
    }
  }
  const W = Math.min(widthPx, w * 1.0);
  return new Paragraph({ spacing: { after: 120 }, children: [new ImageRun({ type: buf[0] === 0x89 ? "png" : "jpg", data: buf, transformation: { width: W, height: Math.round(h * W / w) } })] });
}
function code(lines) {
  return lines.map((l) => new Paragraph({ spacing: { after: 0 }, shading: { fill: "F2F2F2", type: ShadingType.CLEAR, color: "auto" }, children: [new TextRun({ text: l, font: "Consolas", size: 16 })] }));
}

const TESTS = [
  ["R01", "J1", "VLAN et trunks", "show vlan brief ; show interfaces trunk (4 switchs)", "VLAN 10/20/30/99 au Siège, 10/99 en agence ; Gi0/1 en trunk 802.1Q", "Conforme sur les 4 switchs", "docs/tests/SW-*.txt", "OK"],
  ["R02", "J1", "SVI de gestion VLAN 99", "show ip interface brief (switchs)", "SVI up/up", ".170, .178, .186, .194 up/up", "docs/tests/SW-*.txt", "OK"],
  ["R03", "J1", "Topologie : 2 PC par site", "Vue logique Packet Tracer", "4 sites, 2 PC minimum chacun, serveurs du Siège", "8 PC, 5 serveurs, 5 routeurs, 4 switchs", "J1_topologie_2PC_par_site.jpg", "OK"],
  ["R04", "J2", "Voisins OSPF", "show ip ospf neighbor (R-SIEGE)", "3 voisins FULL", "2.2.2.2, 3.3.3.3, 4.4.4.4 FULL", "docs/tests/R-SIEGE-YAOUNDE.txt", "OK"],
  ["R05", "J2", "Route par défaut vers le FAI", "show ip route (agences)", "O*E2 0.0.0.0/0", "O*E2 via 10.20.1.149 / .153", "docs/tests/R-BAFOUSSAM.txt, R-GAROUA.txt", "OK"],
  ["R06", "J2", "DHCP centralisé et relais", "PC en DHCP ; ping vers Internet", "Bail du bon pool, passerelle et DNS 10.20.1.98", "7 PC servis (ex. PC-DOUALA2 10.20.0.11) ; ping 4/4", "J2_PC-DOUALA2_DHCP_ping_FAI.jpg", "OK"],
  ["R07", "J3", "DNS et intranet en DMZ", "Navigateur : http://intranet.cep.local", "Portail affiché depuis une agence", "Portail affiché depuis PC-GAROUA1", "J3_intranet_depuis_PC-GAROUA1.jpg", "OK"],
  ["R08", "J3-T1", "SSH v2, Telnet interdit", "ssh -l admin_cep 10.20.1.169 ; telnet 10.20.1.169 (PC-ADMIN)", "SSH accepté, Telnet refusé", "Invite R-SIEGE-YAOUNDE# ; Telnet coupé", "J3-T1_*.png", "OK"],
  ["R09", "J3-T2", "ACL agences", "Ping PC-GAROUA1 et PC-DOUALA1 → PC-SIEGE1 ; ping DOUALA1 → SRV-MAIL", "Refusé ; services autorisés", "Refusé (Garoua et Douala, après ajout des ACL en sortie le 17/12) ; intranet accessible", "R-SIEGE-YAOUNDE.txt, J3-T2_ACL_Douala_*.jpg", "OK"],
  ["R10", "J3-T3", "PAT", "Page http://200.100.50.10 ; show ip nat translations", "Traduction vers 10.20.1.157", "10.20.1.10:1025 → 10.20.1.157:1025", "docs/tests/R-SIEGE-YAOUNDE.txt", "OK"],
  ["R11", "J3-T4", "VPN IPsec Siège – Douala", "show crypto isakmp sa ; show crypto ipsec sa", "ISAKMP ACTIVE, paquets chiffrés", "QM_IDLE ACTIVE ; 12 encapsulés / 12 décapsulés", "J3-T4_ipsec_sa_R-DOUALA_*.jpg", "OK"],
  ["R12", "J3-T5", "Bonus : bascule Douala", "Coupure de S0/0/0 au Siège, puis rétablissement", "Routes flottantes, VPN de secours, retour OSPF", "S [120/0] via .162 ; tunnel de secours ACTIVE ; OSPF FULL au retour", "J3-T5_*.jpg", "OK"],
  ["R13", "J3-T6", "HTTPS sur la VM Linux", "Capture tshark HTTP puis HTTPS ; curl -I", "HTTP lisible, HTTPS chiffré, redirection 301", "CEP-FIN-2026 en clair en HTTP, 0 fois en HTTPS ; 301", "capture_annotee_HTTP_HTTPS.png", "OK"],
  ["R14", "J3", "Messagerie entre sites", "Envoi douala@cep.cm → garoua@cep.cm, réception POP3", "Mail reçu à Garoua", "Domaine passé en cep.cm ; envoi à réaliser (saisie des mots de passe par l'équipe)", "À capturer", "À FAIRE"],
];

const W = [800, 900, 1900, 2900, 2600, 2900, 2100, 900];
const header = new TableRow({ tableHeader: true, children: ["N°", "Jour", "Objectif", "Procédure", "Résultat attendu", "Résultat obtenu", "Preuve", "Statut"].map((h, i) => cell(h, W[i], { fill: "1F3864", bold: true, color: "FFFFFF" })) });
const rows = TESTS.map((t) => new TableRow({ children: t.map((v, i) => cell(v, W[i], i === 7 ? { bold: true, fill: v === "OK" ? "E2F0D9" : "FCE4D6" } : {})) }));
const synthese = new Table({ width: { size: 15000, type: WidthType.DXA }, columnWidths: W, rows: [header, ...rows] });

const preuves = [];
function bloc(titre, intro, items) {
  preuves.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: titre, font: FONT })] }));
  if (intro) preuves.push(p(intro));
  items.forEach((x) => (Array.isArray(x) ? preuves.push(...x) : preuves.push(x)));
}
bloc("R01 – R02 · VLAN, trunks et SVI (SW-DOUALA)", null, [code(fs.readFileSync(T("docs/tests/SW-DOUALA.txt"), "utf8").split(/\r?\n/).slice(0, 26))]);
bloc("R03 · Topologie Packet Tracer, 2 PC par site", null, [img("docs/tests/captures/J1_topologie_2PC_par_site.jpg", 600)]);
const siege = fs.readFileSync(T("docs/tests/R-SIEGE-YAOUNDE.txt"), "utf8").split(/\r?\n/);
bloc("R04 · Voisins OSPF du Siège", null, [code(siege.slice(18, 22))]);
const garoua = fs.readFileSync(T("docs/tests/R-GAROUA.txt"), "utf8").split(/\r?\n/);
bloc("R05 · Route par défaut redistribuée (R-GAROUA)", null, [code(garoua.filter((l) => l.includes("O*E2") || l.startsWith("Gateway")))]);
bloc("R06 · DHCP relayé et accès Internet (PC-DOUALA2)", "Adresse 10.20.0.11 obtenue par DHCP depuis SRV-DHCP (Siège), puis ping 4/4 vers SRV-PUBLIC-FAI.", [img("docs/tests/captures/J2_PC-DOUALA2_DHCP_ping_FAI.jpg", 520)]);
bloc("R07 · Intranet en DMZ depuis Garoua", null, [img("docs/tests/captures/J3_intranet_depuis_PC-GAROUA1.jpg", 560)]);
bloc("R08 · SSH v2 accepté, Telnet refusé", null, [img("docs/tests/captures/J3-T1_ssh_PC-ADMIN_ok.png", 200), img("docs/tests/captures/J3-T1_telnet_refuse.png", 430)]);
bloc("R09 · ACL_FILTER_AGENCES : compteurs", "La ligne 155 (deny interne vers interne) a bloqué 4 paquets lors du ping Garoua → Siège ; les services autorisés (DNS, DHCP, web) ont leurs propres correspondances.", [code(siege.filter((l) => /^\s+(80|100|140|155|160) /.test(l))),
  p("Depuis Douala, le trafic arrive par le VPN et contournait l'ACL d'entrée : le 17/12 les pings passaient. Après ajout d'ACL_LAN_OUT et ACL_SRV_OUT en sortie, ils sont refusés. La capture montre avant puis après."),
  img("docs/tests/captures/J3-T2_ACL_Douala_avant_apres.jpg", 430),
  p("Intranet toujours accessible depuis Douala ; DHCP et messagerie du Siège fonctionnels :"),
  img("docs/tests/captures/J3_intranet_depuis_PC-DOUALA1.jpg", 560), img("docs/tests/captures/J3_PC-SIEGE1_DHCP_mail_apres_ACL.jpg", 560)]);
bloc("R10 · Traduction PAT", null, [code(siege.filter((l) => l.includes("200.100.50.10") || l.startsWith("Pro ")))]);
bloc("R11 · VPN IPsec Siège – Douala", null, [img("docs/tests/captures/J3-T4_ipsec_sa_R-DOUALA_1.jpg", 560), img("docs/tests/captures/J3-T4_ipsec_sa_R-DOUALA_2.jpg", 560)]);
bloc("R12 · Bascule bonus Douala", "1) WAN 1 coupé : routes flottantes AD 120 ; 2) VPN de secours et PAT actifs ; 3) WAN 1 rétabli : retour OSPF.", [
  img("docs/tests/captures/J3-T5_1_WAN1_coupe_routes_AD120.jpg", 560), img("docs/tests/captures/J3-T5_2_VPN_secours_et_PAT.jpg", 560), img("docs/tests/captures/J3-T5_3_WAN1_retabli.jpg", 560)]);
bloc("R13 · HTTP contre HTTPS (capture annotée)", null, [img("docs/vm_linux/preuves/capture_annotee_HTTP_HTTPS.png", 640), code(fs.readFileSync(T("docs/vm_linux/preuves/redirection_apres_restauration.txt"), "utf8").split(/\r?\n/).filter(Boolean))]);
bloc("R14 · Messagerie entre sites (à faire)", "Le client mail de Packet Tracer refuse les adresses en .local : le domaine de SRV-MAIL est passé en cep.cm (16/12). Reste à configurer Desktop > Email sur PC-DOUALA1 et PC-GAROUA1 (serveurs 10.20.1.100, comptes douala et garoua), envoyer un mail de Douala vers Garoua puis faire Receive à Garoua, et coller ici la capture.", []);

const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: 20 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 30, bold: true, color: "1F3864" }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 22, bold: true, color: "2E75B6" }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838, orientation: "landscape" }, margin: { top: 900, bottom: 900, left: 900, right: 900 } } },
    headers: { default: new Header({ children: [p("Microfinance CEP · Dabare-Technology · Cahier de recette", { size: 16, color: "7F7F7F" })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ children: ["Page ", PageNumber.CURRENT], font: FONT, size: 16, color: "7F7F7F" })] })] }) },
    children: [
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: "Cahier de recette — Réseau Microfinance Cam-Épargne Plus", font: FONT })] }),
      p("Maquette Cisco Packet Tracer CEP_Topologie.pkt et VM Linux CEP-VM-Intranet. Équipe Dabare-Technology, ULC-ICAM. Recette réalisée du 15 au 17/12/2026. 13 tests sur 14 réussis ; la messagerie entre sites reste à prouver."),
      synthese,
      new Paragraph({ children: [new PageBreak()] }),
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: "Preuves", font: FONT })] }),
      ...preuves,
    ],
  }],
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(OUT, b); console.log("OK", OUT); });
