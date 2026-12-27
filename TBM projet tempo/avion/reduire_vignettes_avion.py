# -*- coding: utf-8 -*-
"""Reduit les rendus aux tailles exactes de la documentation et les range dans le paquet.
python reduire_vignettes_avion.py <dossier des rendus> <dossier paquet>"""
import os, sys
from PIL import Image

BRUT, RACINE = sys.argv[1], sys.argv[2]
AV = os.path.join("PackageSources", "SimObjects", "Airplanes", "Rays_TBM960_Nez")
# nom final : (prefixe du rendu, taille, transparent) ; tailles et opacite : page Thumbnails et page Modular SimObject Project Structure
JEU = {"thumbnail.png": ("thumbnail", (720, 344), False), "thumbnail_button.png": ("button", (830, 260), True), "thumbnail_side.png": ("side", (930, 340), True)}
CIBLES = {os.path.join(AV, "presets", "Rays", "TBM960_Nez"): "demo",
          os.path.join(AV, "liveries", "Rays", "Blanc_Neutre"): "blanc",
          os.path.join(AV, "liveries", "Rays", "Cone_Noir"): "noir",
          os.path.join(AV, "liveries", "Rays", "Noir_Integral"): "integral"}


def reduit(source, taille, transparent, cible, **options):
    im = Image.open(os.path.join(BRUT, source + ".png")).convert("RGBA")
    assert im.size[0] == 2 * taille[0] and im.size[1] == 2 * taille[1], (source, im.size, taille)
    if transparent:
        im = im.resize(taille, Image.LANCZOS)                 # Pillow premultiplie l'alpha pendant la reduction : pas de lisere
    else:
        assert im.getchannel("A").getextrema() == (255, 255), source
        im = im.convert("RGB").resize(taille, Image.LANCZOS)
    os.makedirs(os.path.dirname(cible), exist_ok=True)
    im.save(cible, **options)


for dossier, look in CIBLES.items():
    for nom, (prefixe, taille, transparent) in JEU.items():
        reduit(prefixe + "_" + look, taille, transparent, os.path.join(RACINE, dossier, "thumbnail", nom), optimize=True)
reduit("variation_demo", (660, 300), False, os.path.join(RACINE, AV, "presets", "Rays", "TBM960_Nez", "thumbnail", "thumbnail_variation.png"), optimize=True)
reduit("contentinfo_demo", (360, 240), False, os.path.join(RACINE, "PackageDefinitions", "rays-aircraft-tbm960-nez", "ContentInfo", "Thumbnail.jpg"), quality=92, subsampling=0)

print("controle")
for d, _, fs in os.walk(RACINE):
    for f in sorted(fs):
        if os.path.basename(d) in ("thumbnail", "ContentInfo"):
            im = Image.open(os.path.join(d, f)); a = im.getchannel("A").getextrema() if im.mode == "RGBA" else None
            coins = [im.getpixel(p)[3] for p in ((0, 0), (im.size[0] - 1, 0), (0, im.size[1] - 1), (im.size[0] - 1, im.size[1] - 1))] if a else None
            boite = im.getchannel("A").getbbox() if a else None
            print("%-78s %-10s %-5s %-4s alpha=%s coins=%s sujet=%s %d octets" % (os.path.relpath(os.path.join(d, f), RACINE), "%dx%d" % im.size, im.format, im.mode, a, coins, boite, os.path.getsize(os.path.join(d, f))))
