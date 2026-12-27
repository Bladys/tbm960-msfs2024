"""Controle des cadrages de l'avion complet : les vues fixes de cameras.cfg dessinees avec les modeles exportes.
python rendu_cameras_avion.py <cameras.cfg> <images> <model nez> <model fuselage> [numeros...]"""
import sys, os, re, json
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/paquet/brouillon/cameras_verification")
import numpy as np, rendu_cameras as R
from PIL import ImageDraw
CFG, OUT, NEZ, FUS = sys.argv[1:5]; VOULUS = set(map(int, sys.argv[5:])); os.makedirs(OUT, exist_ok=True)
R.COULEURS.update({"TBM960_FUSELAGE_AV": (226, 226, 230), "TBM960_FUSELAGE_AR": (206, 60, 50), "TBM960_EMPENNAGE": (170, 176, 186), "TBM960_OUVRANTS": (228, 206, 150), "TBM960_CABINE": (176, 150, 120), "TBM960_PARE_BRISE": (120, 160, 190), "TBM960_HUBLOTS": (120, 160, 190), "TBM960_TRAIN": (190, 196, 200), "TBM960_SOUTE": (120, 170, 120), "TBM960_ROUE": (50, 50, 54)})


def scene(ouverts=(), capot=False):
    tris, cols = [], []; L = [(NEZ, "TBM960_CAPOT_LOD1"), (NEZ, "TBM960_HELICE_LOD1"), (NEZ, "TBM960_TRAIN_LOD1"), (FUS, "TBM960_FUSELAGE_LOD1")]
    for d, n in L:
        m = R.Modele(d, n)
        for a in ouverts: m.fin_animation(a)
        for t, noeud, mat in m.triangles(("PROP_ROTATION", "VENTRE_ARRIERE") + (() if "GPU_CABLE_MONTRE" in ouverts else ("GPU_CABLE",))):
            if "PARE_BRISE" in mat or "HUBLOTS" in mat: continue
            tris.append(t); cols.append(np.tile(R.COULEURS.get(mat, (180, 180, 180)), (len(t), 1)))
    return np.concatenate(tris), np.concatenate(cols).astype(float)


c = R.lire_cfg(CFG); e = R.triplet(c["VIEWS"]["eyepoint"]) * .3048; oeil = np.array([e[1], e[2], e[0]])
an = json.load(open(os.path.join(os.path.dirname(FUS), "fuselage.json")))["animations"]; ferme = None; ouvert = None
for s, d in c.items():
    m = re.fullmatch(r"CAMERADEFINITION\.(\d+)", s)
    if not m or (VOULUS and int(m.group(1)) not in VOULUS): continue
    n = int(m.group(1)); pos = oeil + R.triplet(d["initialxyz"]); pbh = R.triplet(d["initialpbh"]); fv = R.fov_vertical(float(d.get("initialzoom", 1)), "v")
    if re.search("PORTES|COFFRE|CABINE", d["title"].upper()): ouvert = ouvert or scene(tuple(an)); g = ouvert
    else: ferme = ferme or scene(); g = ferme
    im, peint, dmin, coupes = R.dessiner(*g, pos, -pbh[0], pbh[2], fv); yy, xx = np.nonzero(peint)
    print("%2d %-24s pos %s tangage %.1f cap %.1f champ v %.1f | plus proche %.2f m | sol %.2f m | x %d-%d y %d-%d (%d %%) | coupes %d" % (n, d["title"], pos.round(2), pbh[0], pbh[2], fv, dmin, pos[1] - R.SOL_Y, xx.min(), xx.max(), yy.min(), yy.max(), 100 * peint.mean(), coupes), flush=True)
    ImageDraw.Draw(im).text((8, 8), "%d %s" % (n, d["title"]), fill=(20, 20, 20)); im.save(os.path.join(OUT, "cam_%02d.png" % n))
