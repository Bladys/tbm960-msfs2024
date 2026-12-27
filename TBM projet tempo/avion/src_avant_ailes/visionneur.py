# -*- coding: utf-8 -*-
"""Assemble le visionneur : un seul fichier HTML, sans dependance, utilisable hors ligne.
python visionneur.py <projet> <travail> [fichier de sortie]      (Python avec Pillow ; apres visionneur_donnees.py)"""
import sys, os, io, json, base64
from PIL import Image

PROJET, TRAVAIL = sys.argv[1:3]; ICI = os.path.dirname(os.path.abspath(__file__)); Image.MAX_IMAGE_PIXELS = None
SORTIE = sys.argv[3] if len(sys.argv) > 3 else os.path.join(PROJET, "VISIONNEUR_TBM960.html")
b64 = lambda b: base64.b64encode(b).decode("ascii"); blocs = []; poids = {}

# lettre du visionneur : (dossier, jeu, taille de la couleur, taille du relief, jeu dont l'occlusion et le relief sont partages)
JEUX = dict(H=("texture", "TBM960_HELICE", 4096, 4096, None), C=("texture", "TBM960_CONE", 4096, 4096, None), P=("texture.CONE_NOIR", "TBM960_CONE", 4096, 4096, "C"),
            K=("texture", "TBM960_CAPOT", 4096, 2048, None), B=("texture.BLANC_NEUTRE", "TBM960_CAPOT", 2048, 2048, "K"), M=("texture", "TBM960_MOTEUR", 2048, 2048, None), N=("texture", "TBM960_ALENTOUR", 2048, 2048, None),
            I=("texture", "TBM960_CAPOT_INT", 1024, 1024, None), G=("texture", "TBM960_TAMIS", 256, 256, None), F=("texture", "TBM960_GAUFRE", 512, 512, None),
            T=("texture", "TBM960_TRAIN", 2048, 2048, None), S=("texture", "TBM960_SOUTE", 2048, 2048, None), W=("texture.BLANC_NEUTRE", "TBM960_SOUTE", 2048, 1024, "S"), R=("texture", "TBM960_ROUE", 2048, 1024, None),
            a=("texture", "TBM960_FUSELAGE_AV", 4096, 1024, None), b=("texture", "TBM960_FUSELAGE_AR", 4096, 1024, None), q=("texture", "TBM960_EMPENNAGE", 2048, 1024, None), d=("texture", "TBM960_OUVRANTS", 2048, 2048, None), c=("texture", "TBM960_CABINE", 2048, 2048, None), e=("texture", "TBM960_ETIQUETTES", 2048, 256, None), i=("texture", "TBM960_IMMATRICULATION_APERCU", 1024, 256, None),
            a2=("texture.BLANC_NEUTRE", "TBM960_FUSELAGE_AV", 1024, 1024, "a"), b2=("texture.BLANC_NEUTRE", "TBM960_FUSELAGE_AR", 1024, 1024, "b"), q2=("texture.BLANC_NEUTRE", "TBM960_EMPENNAGE", 1024, 1024, "q"), d2=("texture.BLANC_NEUTRE", "TBM960_OUVRANTS", 1024, 1024, "d"),
            e2=("texture.BLANC_NEUTRE", "TBM960_ETIQUETTES", 2048, 256, "e"), i2=("texture.BLANC_NEUTRE", "TBM960_IMMATRICULATION_APERCU", 1024, 256, "i"), j=("texture", "TBM960_IMMATRICULATION_DERIVE_APERCU", 1024, 256, None))
for l, b in (("K3", "K"), ("S3", "S"), ("a3", "a"), ("b3", "b"), ("q3", "q"), ("d3", "d")): JEUX[l] = ("texture.NOIR_INTEGRAL", JEUX[b][1], 1024 if b in "Sq" else 2048, 1024, b)
JEUX.update(e3=("texture.NOIR_INTEGRAL", "TBM960_ETIQUETTES", 2048, 256, "e"), i3=("texture.NOIR_INTEGRAL", "TBM960_IMMATRICULATION_APERCU", 1024, 256, None), j3=("texture.NOIR_INTEGRAL", "TBM960_IMMATRICULATION_DERIVE_APERCU", 1024, 256, None))      # i3, j3 : leur transparence change avec la livree
JEUX = {l: j for l, j in JEUX.items() if os.path.exists(os.path.join(PROJET, j[0], j[1] + "_ALBD.png"))}


def lit(dossier, jeu, sorte):
    return Image.open(os.path.join(PROJET, dossier, "%s_%s.png" % (jeu, sorte)))


def ajoute(l, nom, im, taille, q):
    im = im if im.width <= taille else im.resize((taille, taille), Image.LANCZOS); f = io.BytesIO(); im.save(f, "WEBP", quality=q, method=6); d = f.getvalue(); poids[l] = poids.get(l, 0) + len(d)
    blocs.append('<script type="text/plain" id="tex-%s-%s">%s</script>' % (l, nom, b64(d)))


for l, (dossier, jeu, tc, tr, partage) in JEUX.items():
    couleur = lit(dossier, jeu, "ALBD")
    if l[0] in "eij":                                         # planche d'etiquettes : couleur et transparence seulement, encre lisse et mate
        ajoute(l, "couleur", couleur.convert("RGB"), tc, 88)
        for nom, v in (("rugosite", 90), ("metal", 0), ("nx", 128), ("ny", 128))[:2 if partage else 4]: ajoute(l, nom, Image.new("L", (8, 8), v), 8, 90)
        if not partage: ajoute(l, "occlusion", couleur.getchannel("A"), tc, 84)
        continue
    ajoute(l, "couleur", couleur.convert("RGB"), tc, 90); ao, ru, me = lit(dossier, jeu, "COMP").convert("RGB").split(); ajoute(l, "rugosite", ru, tr, 84); ajoute(l, "metal", me, tr, 84)
    if not partage:                                   # l'occlusion et le relief ne changent pas avec la livree
        ajoute(l, "occlusion", couleur.getchannel("A") if l == "G" else ao, tr, 84)       # tamis : la transparence du grillage remplace l'occlusion
        x, y, _ = lit(dossier, jeu, "NORM").convert("RGB").split(); ajoute(l, "nx", x, tr, 90); ajoute(l, "ny", y, tr, 90)
meta = json.load(open(os.path.join(TRAVAIL, "visionneur.json"), encoding="utf-8")); meta["jeux"] = [[l, j[4], {"H": 2048, "K": 2048, "a": 2048, "b": 2048}.get(l, 1024)] for l, j in JEUX.items()]; meta["livrees"] = [{}, {k: v for k, v in {"K": "B", "S": "W", "a": "a2", "b": "b2", "q": "q2", "d": "d2", "e": "e2", "i": "i2"}.items() if v in JEUX}, {**{k: k + "3" for k in "KSabqdeij" if k + "3" in JEUX}, "C": "P", "VH": "V"}]   # lettre, jeu dont le relief est partage, taille sur petit ecran
geo = open(os.path.join(TRAVAIL, "visionneur.bin"), "rb").read()
page = open(os.path.join(ICI, "visionneur_modele.html"), encoding="utf-8").read()
for cle, val in (("/*META*/null", json.dumps(meta, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")), ("<!--DONNEES-->", '<script type="text/plain" id="geo">%s</script>\n%s' % (b64(geo), "\n".join(blocs)))):
    assert page.count(cle) == 1, cle; page = page.replace(cle, val)
open(SORTIE, "w", encoding="utf-8", newline="\n").write(page)
print("%s : %.1f Mo (geometrie %.1f Mo, textures %.1f Mo : %s)" % (SORTIE, os.path.getsize(SORTIE) / 1e6, len(geo) / 1e6, sum(poids.values()) / 1e6, ", ".join("%s %.1f" % (k, v / 1e6) for k, v in poids.items())))
