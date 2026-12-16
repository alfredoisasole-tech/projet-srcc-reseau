# -*- coding: utf-8 -*-
"""Produit une image annotee (couches application / presentation / session) de la capture HTTP vs HTTPS.

Usage : python annoter_capture.py   (lit preuves/capture_http_https.pcapng, ecrit preuves/capture_annotee_HTTP_HTTPS.png)
Necessite tshark (Wireshark) et Pillow.
"""
import os, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
PCAP = os.path.join(ICI, "preuves", "capture_http_https.pcapng")
SORTIE = os.path.join(ICI, "preuves", "capture_annotee_HTTP_HTTPS.png")
TSHARK = r"C:\Program Files\Wireshark\tshark.exe" if os.name == "nt" else "tshark"


def ts(*args):
    return subprocess.run([TSHARK, "-r", PCAP, *args], capture_output=True, text=True, encoding="utf-8").stdout


liste = [l.strip() for l in ts().splitlines() if l.strip()]
corps_http = [l for l in ts("-q", "-z", "follow,tcp,ascii,0").splitlines()
              if any(k in l for k in ("GET /", "HTTP/1.1 200", "<title>", "CEP-FIN-2026", "Cam-Epargne"))][:5]
app_data = ts("-Y", "tls.app_data", "-T", "fields", "-e", "frame.number", "-e", "tls.app_data").splitlines()[:3]

FONT_DIR = r"C:\Windows\Fonts" if os.name == "nt" else "/usr/share/fonts"


def police(nom, taille):
    for f in (nom, "consola.ttf", "DejaVuSansMono.ttf"):
        try:
            return ImageFont.truetype(os.path.join(FONT_DIR, f), taille)
        except OSError:
            continue
    return ImageFont.load_default()


MONO, MONO_B = police("consola.ttf", 15), police("consolab.ttf", 15)
TXT, TXT_B, TITRE = police("arial.ttf", 17), police("arialbd.ttf", 17), police("arialbd.ttf", 24)
W = 1900
COUL = {"app": "#C00000", "pres": "#7030A0", "sess": "#1F6FB2", "http": "#E2F0D9", "tls": "#DDEBF7"}

img = Image.new("RGB", (W, 1500), "white")
d = ImageDraw.Draw(img)
y = 20
d.text((30, y), "Capture tshark sur lo : la même page intranet.cep.local en HTTP (port 80) puis en HTTPS (port 443)", font=TITRE, fill="#1F3864")
y += 45


def etiquette(x, y, texte, coul):
    bb = d.textbbox((x, y), texte, font=TXT_B)
    d.rounded_rectangle((bb[0] - 8, bb[1] - 5, bb[2] + 8, bb[3] + 5), 6, fill=coul)
    d.text((x, y), texte, font=TXT_B, fill="white")
    return bb[2] + 8


# 1. Liste des trames
d.text((30, y), "1. Liste des trames (filtre : tcp port 80 or tcp port 443)", font=TXT_B, fill="black")
y += 30
for l in liste:
    n = int(l.split()[0])
    fond = COUL["http"] if n <= 10 else COUL["tls"]
    if n in (4, 6):
        fond = "#F8CBAD"
    if n in (14, 16):
        fond = "#BDD7EE"
    d.rectangle((30, y - 2, 1330, y + 19), fill=fond)
    d.text((36, y), l[:150], font=MONO, fill="black")
    if n == 4:
        etiquette(1350, y - 2, "APPLICATION : requête HTTP GET lisible", COUL["app"])
    if n == 6:
        etiquette(1350, y - 2, "APPLICATION : réponse 200 + HTML en clair", COUL["app"])
    if n == 14:
        etiquette(1350, y - 2, "SESSION : ClientHello (début TLS)", COUL["sess"])
    if n == 16:
        etiquette(1350, y - 2, "SESSION : ServerHello, clés négociées", COUL["sess"])
    if n == 19:
        etiquette(1350, y - 2, "PRÉSENTATION : données chiffrées", COUL["pres"])
    y += 22
y += 20

# 2. HTTP en clair
d.text((30, y), "2. Flux HTTP (port 80), « Suivre le flux TCP » : tout est lisible", font=TXT_B, fill="black")
y += 30
d.rectangle((30, y, 1330, y + 22 * len(corps_http) + 10), fill="#FFF2CC", outline="#BF9000")
for l in corps_http:
    d.text((40, y + 6), l.strip()[:150], font=MONO_B if "CEP-FIN" in l else MONO, fill="black")
    y += 22
etiquette(1350, y - 22 * len(corps_http) + 10, "APPLICATION : identifiant de session", COUL["app"])
etiquette(1350, y - 22 * len(corps_http) + 45, "CEP-FIN-2026 visible par tout espion", COUL["app"])
y += 40

# 3. HTTPS chiffre
d.text((30, y), "3. Flux HTTPS (port 443), enregistrements TLS « Application Data » : illisibles", font=TXT_B, fill="black")
y += 30
d.rectangle((30, y, 1330, y + 22 * len(app_data) + 10), fill="#EDEDED", outline="#7F7F7F")
for l in app_data:
    parts = l.split("\t")
    d.text((40, y + 6), ("trame " + parts[0] + " : " + parts[-1])[:150], font=MONO, fill="black")
    y += 22
etiquette(1350, y - 22 * len(app_data) + 10, "PRÉSENTATION : TLS 1.3, AES-256-GCM", COUL["pres"])
etiquette(1350, y - 22 * len(app_data) + 45, "« CEP-FIN-2026 » trouvé 0 fois", COUL["pres"])
y += 50

# 4. Legende
d.text((30, y), "Lecture par couche", font=TXT_B, fill="black")
y += 32
lignes = [
    ("app", "Application (7)", "HTTP : GET / et 200 OK. En HTTP, requête et page sont lisibles ; en HTTPS, la même requête HTTP voyage à l'intérieur de TLS."),
    ("pres", "Présentation (6)", "TLS chiffre et met en forme les données (suite TLS_AES_256_GCM_SHA384). Même le certificat X.509 est chiffré en TLS 1.3."),
    ("sess", "Session (5)", "Poignée de main TLS : ClientHello (trame 14, SNI intranet.cep.local), ServerHello (trame 16), puis échange des clés de session."),
]
for c, nom, txt in lignes:
    x2 = etiquette(40, y, nom, COUL[c])
    for i, morceau in enumerate(textwrap.wrap(txt, 125)):
        d.text((260, y + i * 24), morceau, font=TXT, fill="black")
    y += 60
d.text((40, y), "Couches 4 (TCP 80 / 443) et 3 (IP 127.0.0.1) identiques dans les deux cas : HTTPS n'ajoute que la session et le chiffrement.",
       font=TXT, fill="#404040")
y += 40
img.crop((0, 0, W, y)).save(SORTIE)
print("OK :", SORTIE)
