# -*- coding: utf-8 -*-
"""Genere le schema reseau CEP en Visio (.vsdx) et en PDF a partir d'une seule description.

Usage : python generer_schema.py   (ecrit CEP_Schema_Reseau.vsdx et CEP_Schema_Reseau.pdf a cote du script)
Unites : pouces, origine en bas a gauche, page A3 paysage.
"""
import math, os, zipfile
from xml.sax.saxutils import escape

ICI = os.path.dirname(os.path.abspath(__file__))
PW, PH = 16.54, 11.69

COUL = {  # type -> (remplissage, bordure)
    "routeur": ("#DCE9F7", "#1F4E79"),
    "switch": ("#E2F0D9", "#38761D"),
    "serveur": ("#FCE4D6", "#C55A11"),
    "pc": ("#EDEDED", "#595959"),
    "nuage": ("#FFF2CC", "#BF9000"),
    "parefeu": ("#F4CCCC", "#990000"),
}
TYPE_NOM = {"routeur": "Routeur Cisco 2911", "switch": "Switch Cisco 2960", "serveur": "Serveur", "pc": "PC", "nuage": "", "parefeu": "Pare-feu (ACL)"}

# Zones (x, y, l, h, titre, couleur de fond)
ZONES = [
    (0.35, 4.75, 4.85, 4.35, "AGENCE DOUALA\nVLAN 10 : 10.20.0.0/25  |  VLAN 99 : 10.20.1.176/29", "#F3F8FD"),
    (5.45, 1.75, 6.15, 7.2, "SIÈGE YAOUNDÉ\nVLAN 10 : 10.20.0.128/25  |  VLAN 20 : 10.20.1.96/28\nVLAN 30 (DMZ) : 10.20.1.112/28  |  VLAN 99 : 10.20.1.168/29", "#F7FBF3"),
    (11.85, 7.05, 4.35, 2.95, "AGENCE BAFOUSSAM\nVLAN 10 : 10.20.1.0/26  |  VLAN 99 : 10.20.1.184/29", "#F3F8FD"),
    (11.85, 3.75, 4.35, 2.95, "AGENCE GAROUA\nVLAN 10 : 10.20.1.64/27  |  VLAN 99 : 10.20.1.192/29", "#F3F8FD"),
    (5.45, 9.5, 6.15, 1.4, "FAI / INTERNET (simulé)  —  LAN 200.100.50.0/24", "#FFFBEA"),
]

# Equipements : cle -> (x centre, y centre, type, nom, details)
N = {
    "RFAI": (8.5, 10.05, "routeur", "R-FAI", "G0/0 10.20.1.158\nG0/1 200.100.50.1"),
    "SFAI": (6.45, 10.05, "serveur", "SRV-PUBLIC-FAI", "200.100.50.10 (HTTP)"),
    "RSG": (8.5, 7.55, "routeur", "R-SIEGE-YAOUNDE", "OSPF RID 1.1.1.1 | PAT | ACL\nVPN IPsec | SSH v2"),
    "SWSG": (8.5, 5.55, "switch", "SW-SIEGE-YAOUNDE", "SVI VLAN 99 : 10.20.1.170"),
    "DNS": (6.15, 3.05, "serveur", "SRV-DNS", "VLAN 20\n10.20.1.98"),
    "DHCP": (7.35, 3.05, "serveur", "SRV-DHCP", "VLAN 20\n10.20.1.99"),
    "MAIL": (8.55, 3.05, "serveur", "SRV-MAIL", "VLAN 20\n10.20.1.100"),
    "WEB": (9.75, 3.05, "serveur", "SRV-WEB-DMZ", "VLAN 30 (DMZ)\n10.20.1.114"),
    "PCS": (10.95, 3.05, "pc", "PC-SIEGE1", "VLAN 10\nDHCP"),
    "ADM": (10.75, 4.5, "pc", "PC-ADMIN", "VLAN 99 — 10.20.1.171"),
    "RDL": (4.05, 7.55, "routeur", "R-DOUALA", "OSPF RID 2.2.2.2\nVPN IPsec"),
    "SWDL": (1.65, 7.55, "switch", "SW-DOUALA", "SVI 10.20.1.178"),
    "PCDL": (1.65, 5.6, "pc", "PC-DOUALA1", "VLAN 10 — DHCP"),
    "PCDL2": (3.05, 5.6, "pc", "PC-DOUALA2", "VLAN 10 — DHCP"),
    "RBF": (12.95, 8.75, "routeur", "R-BAFOUSSAM", "OSPF RID 3.3.3.3"),
    "SWBF": (15.05, 8.75, "switch", "SW-BAFOUSSAM", "SVI 10.20.1.186"),
    "PCBF": (15.05, 7.55, "pc", "PC-BAFOUSSAM1", "VLAN 10 — DHCP"),
    "PCBF2": (13.75, 7.55, "pc", "PC-BAFOUSSAM2", "VLAN 10 — DHCP"),
    "RGA": (12.95, 5.45, "routeur", "R-GAROUA", "OSPF RID 4.4.4.4"),
    "SWGA": (15.05, 5.45, "switch", "SW-GAROUA", "SVI 10.20.1.194"),
    "PCGA": (15.05, 4.25, "pc", "PC-GAROUA1", "VLAN 10 — DHCP"),
    "PCGA2": (13.75, 4.25, "pc", "PC-GAROUA2", "VLAN 10 — DHCP"),
    "FW": (6.85, 6.1, "parefeu", "PARE-FEU", "ACL sur R-SIEGE-YAOUNDE\nfiltrage agences + DMZ"),
}
BW, BH = 1.55, 0.78  # taille des boites (pc/serveur un peu plus petits)

# Liens : (a, b, style, etiquette, decalage etiquette (dx, dy), points intermediaires)
# style : serie / serie2 / trunk / eth
L = [
    ("RSG", "RDL", "serie", "WAN 1 — 10.20.1.144/30 — S0/0/0 .145 <-> .146\nOSPF zone 0 + tunnel VPN IPsec principal", (0, 0.32), [], 0.12),
    ("RSG", "RDL", "serie2", "WAN 5 (bonus) — 10.20.1.160/30 — S0/1/1 .161 <-> S0/0/1 .162\nroutes flottantes AD 120 + VPN de secours", (-0.8, -0.5), [], -0.12),
    ("RSG", "RBF", "serie", "WAN 2 — 10.20.1.148/30\nS0/0/1 .149 <-> S0/0/0 .150", (0.75, -0.5), [], 0),
    ("RSG", "RGA", "serie", "WAN 3 — 10.20.1.152/30\nS0/1/0 .153 <-> S0/0/0 .154", (-0.15, -0.3), [], 0),
    ("RSG", "RFAI", "eth", "WAN 4 — 10.20.1.156/30\nG0/1 .157 (PAT outside) <-> .158", (1.45, 0.48), [], 0),
    ("RFAI", "SFAI", "eth", "", (0, 0), [], 0),
    ("RSG", "SWSG", "trunk", "Trunk 802.1Q (G0/0 <-> G0/1)\nVLAN 10, 20, 30, 99", (0.95, 0), [], 0),
    ("RDL", "SWDL", "trunk", "Trunk 802.1Q\nVLAN 10, 99", (0, 0.3), [], 0),
    ("RBF", "SWBF", "trunk", "", (0, 0.2), [], 0),
    ("RGA", "SWGA", "trunk", "", (0, 0.2), [], 0),
    ("SWDL", "PCDL", "eth", "", (0, 0), [], 0),
    ("SWBF", "PCBF", "eth", "", (0, 0), [], 0),
    ("SWGA", "PCGA", "eth", "", (0, 0), [], 0),
    ("SWDL", "PCDL2", "eth", "", (0, 0), [], 0),
    ("SWBF", "PCBF2", "eth", "", (0, 0), [], 0),
    ("SWGA", "PCGA2", "eth", "", (0, 0), [], 0),
    ("FW", "RSG", "fw", "", (0, 0), [], 0),
    ("SWSG", "DNS", "eth", "", (0, 0), [], 0),
    ("SWSG", "DHCP", "eth", "", (0, 0), [], 0),
    ("SWSG", "MAIL", "eth", "", (0, 0), [], 0),
    ("SWSG", "WEB", "eth", "", (0, 0), [], 0),
    ("SWSG", "PCS", "eth", "", (0, 0), [], 0),
    ("SWSG", "ADM", "eth", "", (0, 0), [], 0),
]
STYLE = {  # couleur, epaisseur (pt), tirets
    "serie": ("#C00000", 2.25, False),
    "serie2": ("#ED7D31", 2.25, True),
    "trunk": ("#2E75B6", 2.5, False),
    "eth": ("#404040", 1.0, False),
    "fw": ("#990000", 1.5, True),
}

TITRE = "Microfinance Cam-Épargne Plus (CEP) — Architecture réseau multi-sites"
SOUS_TITRE = "Groupe Dabare-Technology — UCAC-ICAM — Maquette Cisco Packet Tracer — Décembre 2026"
LEGENDE = [("serie", "Liaison série WAN (HWIC-2T)"), ("serie2", "Liaison de secours WAN 5 (bonus)"),
           ("trunk", "Trunk 802.1Q (router-on-a-stick)"), ("eth", "Ethernet (accès / FAI)"),
           ("fw", "Fonction pare-feu portée par le routeur du Siège")]
NOTES = ("Plan d'adressage 10.20.0.0/16 (VLSM)  •  OSPF processus 1, zone 0, route par défaut redistribuée (O*E2)\n"
         "DHCP centralisé (10.20.1.99) via ip helper-address  •  DNS cep.local (10.20.1.98)  •  "
         "Pare-feu : ACL_FILTER_AGENCES / ACL_DMZ  •  PAT vers 10.20.1.157  •  SSH v2 sur les 9 équipements")


def taille(k):
    t = N[k][2]
    if t == "parefeu":
        return 1.6, 0.78
    if t in ("pc", "serveur"):
        return 1.15, 0.72
    return BW, BH


def bord(k, versx, versy):
    """Point sur le bord de la boite k dans la direction de (versx, versy)."""
    x, y = N[k][0], N[k][1]
    w, h = taille(k)
    dx, dy = versx - x, versy - y
    if dx == 0 and dy == 0:
        return x, y
    s = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
    return x + dx * s, y + dy * s


def segments():
    out = []
    for a, b, st, lab, off, pts, decal in L:
        xa, ya = N[a][0], N[a][1] + decal
        xb, yb = N[b][0], N[b][1] + decal
        p1 = bord(a, xb, yb) if decal == 0 else (xa - taille(a)[0] / 2 if xb < xa else xa + taille(a)[0] / 2, ya)
        p2 = bord(b, xa, ya) if decal == 0 else (xb + taille(b)[0] / 2 if xb < xa else xb - taille(b)[0] / 2, yb)
        out.append((p1, p2, st, lab, off))
    return out


# ---------------------------------------------------------------- VSDX
NS = 'xmlns="http://schemas.microsoft.com/office/visio/2012/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'


def c(n, v, u=None):
    return f'<Cell N="{n}" V="{v}"' + (f' U="{u}"' if u else "") + "/>"


class Page:
    def __init__(self):
        self.sh = []
        self.id = 0

    def rect(self, x, y, w, h, fill, line, text="", size=10, bold=False, round_=0.0, lw=1.0, dash=False,
             tcolor="#000000", halign=1, valign=1, nofill=False):
        self.id += 1
        cells = [c("PinX", x + w / 2), c("PinY", y + h / 2), c("Width", w), c("Height", h),
                 c("LocPinX", w / 2), c("LocPinY", h / 2), c("Angle", 0),
                 c("FillForegnd", fill), c("FillPattern", 0 if nofill else 1),
                 c("LineColor", line), c("LineWeight", round(lw / 72, 5), "PT"), c("LinePattern", 2 if dash else 1),
                 c("Rounding", round_), c("VerticalAlign", valign),
                 c("LeftMargin", 0.05), c("RightMargin", 0.05), c("TopMargin", 0.03), c("BottomMargin", 0.03)]
        geo = ('<Section N="Geometry" IX="0">' + c("NoFill", 1 if nofill else 0) + c("NoLine", 0) +
               '<Row T="MoveTo" IX="1">' + c("X", 0) + c("Y", 0) + '</Row>' +
               f'<Row T="LineTo" IX="2">' + c("X", w) + c("Y", 0) + '</Row>' +
               f'<Row T="LineTo" IX="3">' + c("X", w) + c("Y", h) + '</Row>' +
               f'<Row T="LineTo" IX="4">' + c("X", 0) + c("Y", h) + '</Row>' +
               f'<Row T="LineTo" IX="5">' + c("X", 0) + c("Y", 0) + '</Row></Section>')
        self._add(cells, geo, text, size, bold, tcolor, halign)

    def line(self, p1, p2, color, lw, dash):
        self.id += 1
        (x1, y1), (x2, y2) = p1, p2
        w, h = max(abs(x2 - x1), 0.001), max(abs(y2 - y1), 0.001)
        x0, y0 = min(x1, x2), min(y1, y2)
        cells = [c("PinX", x0 + w / 2), c("PinY", y0 + h / 2), c("Width", w), c("Height", h),
                 c("LocPinX", w / 2), c("LocPinY", h / 2), c("Angle", 0),
                 c("LineColor", color), c("LineWeight", round(lw / 72, 5), "PT"), c("LinePattern", 2 if dash else 1),
                 c("FillPattern", 0)]
        geo = ('<Section N="Geometry" IX="0">' + c("NoFill", 1) + c("NoLine", 0) +
               '<Row T="MoveTo" IX="1">' + c("X", x1 - x0) + c("Y", y1 - y0) + '</Row>' +
               '<Row T="LineTo" IX="2">' + c("X", x2 - x0) + c("Y", y2 - y0) + '</Row></Section>')
        self._add(cells, geo, "", 8, False, "#000000", 1)

    def _add(self, cells, geo, text, size, bold, tcolor, halign):
        sec = ('<Section N="Character"><Row IX="0">' + c("Font", 0) + c("Color", tcolor) + c("Style", 1 if bold else 0) +
               c("Size", round(size / 72, 5), "PT") + '</Row></Section>' +
               '<Section N="Paragraph"><Row IX="0">' + c("HorzAlign", halign) + '</Row></Section>')
        t = f"<Text>{escape(text)}</Text>" if text else ""
        self.sh.append(f'<Shape ID="{self.id}" Type="Shape" LineStyle="0" FillStyle="0" TextStyle="0">'
                       + "".join(cells) + sec + geo + t + "</Shape>")

    def xml(self):
        return f'<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n<PageContents {NS} xml:space="preserve"><Shapes>' + "".join(self.sh) + "</Shapes></PageContents>"


def dessiner(cible):
    """cible : objet avec rect(...) et line(...). Meme dessin pour Visio et PDF."""
    cible.rect(0.2, 0.2, PW - 0.4, PH - 0.4, "#FFFFFF", "#7F7F7F", nofill=True, lw=0.75)
    cible.rect(0.35, 10.95, PW - 0.7, 0.6, "#1F3864", "#1F3864", TITRE + "\n" + SOUS_TITRE, size=13, bold=True,
               tcolor="#FFFFFF")
    for x, y, w, h, t, f in ZONES:
        cible.rect(x, y, w, h, f, "#A6A6A6", t, size=8.5, bold=True, round_=0.12, lw=1, dash=True, tcolor="#404040",
                   valign=0)
    cible.rect(9.12, 2.3, 1.26, 1.5, "#FDEDEC", "#990000", "DMZ protégée\nACL_DMZ_IN / OUT", size=6.5, bold=True,
               round_=0.06, lw=1.25, dash=True, tcolor="#990000", valign=2)
    for p1, p2, st, lab, off in segments():
        col, lw, dash = STYLE[st]
        cible.line(p1, p2, col, lw, dash)
    for p1, p2, st, lab, off in segments():
        if lab:
            mx, my = (p1[0] + p2[0]) / 2 + off[0], (p1[1] + p2[1]) / 2 + off[1]
            lw_ = max(len(s) for s in lab.split("\n")) * 0.058 + 0.1
            lh = 0.17 * (lab.count("\n") + 1) + 0.06
            cible.rect(mx - lw_ / 2, my - lh / 2, lw_, lh, "#FFFFFF", STYLE[st][0], lab, size=7, lw=0.5,
                       tcolor=STYLE[st][0] if st != "eth" else "#262626")
    for k, (x, y, t, nom, det) in N.items():
        w, h = taille(k)
        f, b = COUL[t]
        sz = 7.5 if t in ("pc", "serveur") else 8.5
        cible.rect(x - w / 2, y - h / 2, w, h, f, b, nom + "\n" + det, size=sz, bold=False, round_=0.08, lw=1.5)
    # legende
    lx, ly = 0.45, 0.35
    cible.rect(lx, ly, 4.7, 2.06, "#FFFFFF", "#7F7F7F", "", lw=0.75)
    cible.rect(lx + 0.05, ly + 1.78, 4.6, 0.25, "#FFFFFF", "#FFFFFF", "Légende", size=9, bold=True, nofill=True, lw=0)
    for i, (st, txt) in enumerate(LEGENDE):
        yy = ly + 1.64 - i * 0.26
        col, lw, dash = STYLE[st]
        cible.line((lx + 0.15, yy), (lx + 0.85, yy), col, lw, dash)
        cible.rect(lx + 0.95, yy - 0.1, 3.6, 0.2, "#FFFFFF", "#FFFFFF", txt, size=8, nofill=True, lw=0, halign=0)
    for i, t in enumerate(["routeur", "switch", "serveur", "pc", "parefeu"]):
        f, b = COUL[t]
        cible.rect(lx + 0.1 + i * 0.9, ly + 0.07, 0.84, 0.22, f, b, TYPE_NOM[t].replace("Cisco ", ""), size=6.5, lw=1)
    cible.rect(5.45, 0.35, 10.75, 1.2, "#F2F2F2", "#BFBFBF", NOTES, size=8, round_=0.05, lw=0.75)


def ecrire_vsdx(chemin):
    p = Page()
    dessiner(p)
    ct = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Override PartName="/visio/document.xml" ContentType="application/vnd.ms-visio.drawing.main+xml"/>'
          '<Override PartName="/visio/pages/pages.xml" ContentType="application/vnd.ms-visio.pages+xml"/>'
          '<Override PartName="/visio/pages/page1.xml" ContentType="application/vnd.ms-visio.page+xml"/>'
          '<Override PartName="/visio/windows.xml" ContentType="application/vnd.ms-visio.windows+xml"/>'
          '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
          '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
          '</Types>')
    rels = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/document" Target="visio/document.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
            '</Relationships>')
    core = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            f'<dc:title>{escape(TITRE)}</dc:title><dc:creator>Dabare-Technology</dc:creator></cp:coreProperties>')
    app = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n'
           '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
           '<Application>Microsoft Visio</Application></Properties>')
    drels = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n'
             '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
             '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/pages" Target="pages/pages.xml"/>'
             '<Relationship Id="rId2" Type="http://schemas.microsoft.com/visio/2010/relationships/windows" Target="windows.xml"/>'
             '</Relationships>')
    style0 = ('<StyleSheet ID="0" NameU="No Style" Name="No Style">' + c("EnableLineProps", 1) + c("EnableFillProps", 1) +
              c("EnableTextProps", 1) + c("LineWeight", 0.01389) + c("LineColor", "#000000") + c("LinePattern", 1) +
              c("FillForegnd", "#FFFFFF") + c("FillPattern", 1) + c("VerticalAlign", 1) +
              '<Section N="Character"><Row IX="0">' + c("Font", 0) + c("Color", "#000000") + c("Size", 0.1111) +
              '</Row></Section><Section N="Paragraph"><Row IX="0">' + c("HorzAlign", 1) + '</Row></Section></StyleSheet>')
    doc = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n'
           f'<VisioDocument {NS} xml:space="preserve"><DocumentSettings TopPage="0" DefaultTextStyle="0" '
           'DefaultLineStyle="0" DefaultFillStyle="0" DefaultGuideStyle="0"/>'
           '<FaceNames><FaceName NameU="Calibri" UnicodeRanges="-536859905 -1073732485 9 0" '
           'CharSets="536871423 0" Panos="2 15 5 2 2 2 4 3 2 4" Flags="325"/></FaceNames>'
           f'<StyleSheets>{style0}</StyleSheets></VisioDocument>')
    pages = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n'
             f'<Pages {NS} xml:space="preserve"><Page ID="0" NameU="Architecture" Name="Architecture">'
             '<PageSheet LineStyle="0" FillStyle="0" TextStyle="0">' + c("PageWidth", PW) + c("PageHeight", PH) +
             c("ShdwOffsetX", 0.125) + c("ShdwOffsetY", -0.125) + c("PageScale", 1, "IN_F") + c("DrawingScale", 1, "IN_F") +
             c("DrawingSizeType", 0) + c("DrawingScaleType", 0) + c("PrintPageOrientation", 2) +
             '</PageSheet><Rel r:id="rId1"/></Page></Pages>')
    prels = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n'
             '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
             '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/page" Target="page1.xml"/>'
             '</Relationships>')
    win = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n'
           f'<Windows ClientWidth="1600" ClientHeight="900" {NS} xml:space="preserve">'
           f'<Window ID="0" WindowType="Drawing" WindowState="1073741824" WindowLeft="0" WindowTop="0" '
           f'WindowWidth="1600" WindowHeight="900" ContainerType="Page" Page="0" ViewScale="-1" '
           f'ViewCenterX="{PW / 2}" ViewCenterY="{PH / 2}"/></Windows>')
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels)
        z.writestr("docProps/core.xml", core)
        z.writestr("docProps/app.xml", app)
        z.writestr("visio/document.xml", doc)
        z.writestr("visio/_rels/document.xml.rels", drels)
        z.writestr("visio/pages/pages.xml", pages)
        z.writestr("visio/pages/_rels/pages.xml.rels", prels)
        z.writestr("visio/pages/page1.xml", p.xml())
        z.writestr("visio/windows.xml", win)


# ---------------------------------------------------------------- PDF
class PdfCible:
    def __init__(self, canv):
        from reportlab.lib.colors import HexColor
        self.cv, self.H = canv, HexColor

    def rect(self, x, y, w, h, fill, line, text="", size=10, bold=False, round_=0.0, lw=1.0, dash=False,
             tcolor="#000000", halign=1, valign=1, nofill=False):
        cv, k = self.cv, 72
        cv.saveState()
        cv.setStrokeColor(self.H(line))
        cv.setLineWidth(lw)
        cv.setDash(4, 3) if dash else cv.setDash()
        cv.setFillColor(self.H(fill))
        if round_:
            cv.roundRect(x * k, y * k, w * k, h * k, round_ * k, stroke=1 if lw else 0, fill=0 if nofill else 1)
        else:
            cv.rect(x * k, y * k, w * k, h * k, stroke=1 if lw else 0, fill=0 if nofill else 1)
        if text:
            lines = text.split("\n")
            cv.setFillColor(self.H(tcolor))
            lh = size * 1.18
            tot = lh * len(lines)
            if valign == 0:
                ytop = (y + h) * k - 4 - size
            elif valign == 2:
                ytop = y * k + 4 + (len(lines) - 1) * lh
            else:
                ytop = (y + h / 2) * k + tot / 2 - size
            for i, s in enumerate(lines):
                f = "Vera-Bold" if (bold or (i == 0 and size >= 7.5 and not nofill and line != "#FFFFFF")) else "Vera"
                cv.setFont(f, size)
                yy = ytop - i * lh
                if halign == 0:
                    cv.drawString(x * k + 3, yy, s)
                else:
                    cv.drawCentredString((x + w / 2) * k, yy, s)
        cv.restoreState()

    def line(self, p1, p2, color, lw, dash):
        cv, k = self.cv, 72
        cv.saveState()
        cv.setStrokeColor(self.H(color))
        cv.setLineWidth(lw)
        cv.setDash(6, 4) if dash else cv.setDash()
        cv.line(p1[0] * k, p1[1] * k, p2[0] * k, p2[1] * k)
        cv.restoreState()


def ecrire_pdf(chemin):
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    import reportlab
    fdir = os.path.join(os.path.dirname(reportlab.__file__), "fonts")
    pdfmetrics.registerFont(TTFont("Vera", os.path.join(fdir, "Vera.ttf")))
    pdfmetrics.registerFont(TTFont("Vera-Bold", os.path.join(fdir, "VeraBd.ttf")))
    cv = canvas.Canvas(chemin, pagesize=(PW * 72, PH * 72))
    cv.setTitle(TITRE)
    cv.setAuthor("Dabare-Technology")
    dessiner(PdfCible(cv))
    cv.showPage()
    cv.save()


if __name__ == "__main__":
    ecrire_vsdx(os.path.join(ICI, "CEP_Schema_Reseau.vsdx"))
    ecrire_pdf(os.path.join(ICI, "CEP_Schema_Reseau.pdf"))
    try:
        import pymupdf
        d = pymupdf.open(os.path.join(ICI, "CEP_Schema_Reseau.pdf"))
        d[0].get_pixmap(dpi=150).save(os.path.join(ICI, "CEP_Schema_Reseau.png"))
    except ImportError:
        print("pymupdf absent : PNG non regenere")
    print("OK : CEP_Schema_Reseau.vsdx et CEP_Schema_Reseau.pdf")
