# -*- coding: utf-8 -*-
"""Avant / apres a 13 m, portes ouvertes, a la place exacte de la photo du joueur (pause_2412/retour_2512/user_1.png) et aux niveaux que le jeu afficherait alors.
    python images_13m.py <dossier de l'ancien modele> <dossier des quatre modeles> [reglage : ultra, haut ou moyen] [image de sortie]
Le niveau de chaque module est calcule comme le fait le jeu : sphere du dernier niveau, distance a l'oeil, seuil ecrit et plancher tire du nombre de sommets."""
import sys, os, re, json
ICI = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(os.path.join(ICI, "..", "..")); sys.path.insert(0, os.path.join(T, "pause_2412", "retour_2512")); sys.path.append(os.path.join(T, "refonte", "avion", "src"))
import numpy as np
sys.path.insert(0, ICI)
from rapide import SC
from PIL import Image, ImageDraw, ImageFont
import decoupe as DC, plein_format as PF
from gltf_np import Modele
VIEUX, NEUF = sys.argv[1:3]; REG = sys.argv[3] if len(sys.argv) > 3 else "moyen"; SORTIE = sys.argv[4] if len(sys.argv) > 4 else os.path.join(ICI, "avant_apres_13m.png"); PHOTO = os.path.join(T, "pause_2412", "retour_2512"); p = np.load(os.path.join(PHOTO, "cam1.npy")); F, ECRAN = 1834.0, 1440.0
NOM = dict(ultra="Ultra", haut="High", moyen="Medium")


def niveau_affiche(d, m, oeil, reglage):
    """(niveau, distance, taille a l'ecran en %) : le premier niveau dont la taille suffit"""
    L = [(float(a), b) for a, b in re.findall(r'<LOD minSize="([\d.]+)" ModelFile="([^"]+)"', open(os.path.join(d, m + ".xml"), encoding="utf-8").read())]; lo, hi = PF.boite(Modele(os.path.join(d, L[-1][1]))); R, c = np.linalg.norm(hi - lo) / 2, (lo + hi) / 2; dist = float(np.linalg.norm(c - oeil)); s = 200 * F / ECRAN * np.tan(np.arcsin(min(.999, R / dist)))
    for q, (a, f) in enumerate(L):
        j = json.load(open(os.path.join(d, f), encoding="utf-8")); n = sum(j["accessors"][x["attributes"]["POSITION"]]["count"] for y in j["nodes"] if "mesh" in y for x in j["meshes"][y["mesh"]]["primitives"])
        if s >= max(a, DC.plancher(n, reglage)) or q == len(L) - 1: return q, dist, s


def base(p):
    cy, cp, cr = p[3:6]; a = np.array([np.sin(cy) * np.cos(cp), np.sin(cp), np.cos(cy) * np.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); return a, r * np.cos(cr) + h * np.sin(cr), h * np.cos(cr) - r * np.sin(cr)


def cadre(S, r, f):
    a, d, h = base(p); W2 = max(p[7] - r[0], r[2] - p[7]); H2 = max(p[8] - r[1], r[3] - p[8]); LL, HH = int(round(2 * W2 * f)), int(round(2 * H2 * f)); K = SC.camera(p[:3], a, d, H2 / p[6])
    im, Q, X = SC.rend(S, K, LL, HH, None, soleil=(.62, .70, .36)); x0, y0 = int(round((r[0] - p[7] + W2) * f)), int(round((r[1] - p[8] + H2) * f)); return im.crop((x0, y0, x0 + int((r[2] - r[0]) * f), y0 + int((r[3] - r[1]) * f)))


def bouts(d, m, t):
    if not os.path.exists(os.path.join(d, m + "_LOD0.gltf")): return {}
    L = {a["name"]: max(float(M.lit(s["input"])[-1]) for s in a["samplers"]) for M in [Modele(os.path.join(d, m + "_LOD0.gltf"))] for a in M.j.get("animations", [])}; return {k: min(v, L[k]) for k, v in t.items() if k in L}


OUV = dict(PORTE_CABINE=6.67, PORTE_PILOTE=5.33); oeil = p[:3]; txt = {}; S = {}
AUTRES = [("TBM960_AILE_GAUCHE", NEUF), ("TBM960_POSTE", NEUF), ("TBM960_CAPOT", NEUF)]; CP = os.path.join(T, "refonte", "avion", "projet", "model")
for qui, d, M in (("avant", VIEUX, ["TBM960_FUSELAGE"]), ("apres", NEUF, list(DC.MODELES))):
    S[qui] = []; txt[qui] = []
    for m, dd in [(m, d) for m in M] + [(m, x if os.path.exists(os.path.join(x, m + ".xml")) else CP) for m, x in AUTRES]:
        q, dist, s = niveau_affiche(dd, m, oeil, REG); print("%-6s %-20s niveau %d a %.1f m (%.0f %% de l'ecran, reglage %s)" % (qui, m, q, dist, s, NOM[REG])); S[qui] += [x for x in SC.charge([m[7:]], {m[7:]: bouts(dd, m, OUV)}, niveau=q, dossier=dd) if not x["noeud"].startswith(("GPU_CABLE", "CABLE_PP"))]
        if m in M: txt[qui].append("%s %d" % (m[7:].lower(), q))
a = Image.open(os.path.join(PHOTO, "user_1.png")).convert("RGB"); P2 = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", n); R = [("porte cabine entiere", (900, 230, 1130, 665), 2.6), ("haut de la porte cabine", (940, 238, 1125, 305), 6.0), ("bas de la porte et marches", (915, 540, 1100, 650), 6.0), ("porte pilote", (500, 340, 750, 560), 3.0)]
larg = 520; blocs = []
for nom, r, f in R:
    hh = int((r[3] - r[1]) * larg / (r[2] - r[0])); hh = min(hh, 700); w = int((r[2] - r[0]) * hh / (r[3] - r[1])); L = [a.crop(r).resize((w, hh), Image.LANCZOS)] + [cadre(S[k], r, f).resize((w, hh), Image.LANCZOS) for k in ("avant", "apres")]; b = Image.new("RGB", (3 * (larg + 10), hh + 34), "white"); d = ImageDraw.Draw(b)
    for i, (im, t) in enumerate(zip(L, ("photo du joueur", "avant (niveau %s)" % txt["avant"][0].split()[-1], "apres (portes : niveau %s)" % txt["apres"][2].split()[-1]))): d.text((i * (larg + 10) + 4, 4), "%s : %s" % (nom, t), font=P2(18), fill="black"); b.paste(im, (i * (larg + 10), 30))
    blocs.append(b)
o = Image.new("RGB", (3 * (larg + 10), sum(b.size[1] for b in blocs) + 34), "white"); ImageDraw.Draw(o).text((4, 6), "A 13 m, portes ouvertes, reglage %s ; avant : %s ; apres : %s" % (NOM[REG], ", ".join(txt["avant"]), ", ".join(txt["apres"])), font=P2(18), fill="black"); y = 34
for b in blocs: o.paste(b, (0, y)); y += b.size[1]
o.save(SORTIE); print(SORTIE, o.size)
