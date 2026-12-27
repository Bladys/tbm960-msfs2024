# -*- coding: utf-8 -*-
"""Cuit les textures du train avant depuis train1.blend : T (jambe et mecanisme), S (puits, trappes, attaches), R (roue).
blender --background --python cuire_train.py -- <dossier de travail> [lettres] [cartes, par exemple AO,FINITION]        ATLAS=1024 pour un essai rapide

Les pieces d'un meme groupe mobile sont d'abord reunies en un seul maillage : la cuisson va six fois plus vite, et la crasse se loge aussi dans l'angle entre deux pieces
qui se touchent. L'occlusion se cuit par ensemble qui bouge d'un bloc : une piece mobile ne garde pas l'ombre d'une voisine qu'elle quitte. Une tige qui sort de son
fourreau est cuite seule ; le fourreau, lui, garde l'ombre de sa tige.
Les etiquettes et les textes (ETIQUETTE_*, PHARE_MARQUAGE) recoivent l'ombre des pieces mais n'en font aucune : poses a un quart de millimetre, ils laissaient autour d'eux un cadre
de lignes claires sur la peinture. De meme les grandes lettres et les barbes du pneu : elles disparaissent au premier niveau allege, leur ombre restait en lettres noires (constat 25)."""
import sys, os, json
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import cuisson as CU

ARGS = sys.argv[sys.argv.index("--") + 1:]; D = ARGS[0]; LETTRES = ARGS[1] if len(ARGS) > 1 else "TSR"; PASSES = ARGS[2].split(",") if len(ARGS) > 2 else None
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "train1.blend")); CU.prepare(D, json.loads(bpy.context.scene["decors"]))
for o in [x for x in bpy.data.objects if x.name.startswith("PHARE_GLACE")]: bpy.data.objects.remove(o)      # sans image : separee par finaliser_train.py
# CACHE_<groupe> : faces que personne ne voit, retirees des pieces par construire_train.py ; elles restent ici pour faire de l'ombre, sans etre cuites
JEUX = dict(T=("train", CU.TA), S=("soute", CU.TA), R=("roue", CU.TA)); TOUT = [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons)]
JAMBE = {"JAMBE", "TOURNANT", "COMPAS_HAUT"}; SEULS = {"COULISSANT": "JAMBE", "COMPAS_BAS": "JAMBE", "VERIN_TIGE": "VERIN", "AMORT_TIGE": "FIXE"}        # groupe coulissant ou articule : ensemble qui le voit quand meme


def ensemble(o):
    """Pieces cuites ensemble : la jambe, chaque tige coulissante seule, la roue seule, chaque trappe, le reste avec le puits."""
    g = o["os"]; return g if g in SEULS else "JAMBE" if g in JAMBE else "ROUE" if g == "ROUE" else g if g in ("PORTE_G", "PORTE_D") else "VERIN" if g.startswith("VERIN") else "FIXE"


def marque(o): return o.name.startswith("ETIQUETTE_") or o.name in ("PHARE_MARQUAGE", "ROUE_LETTRES_PNEU", "ROUE_BARBES")


def normales(me):
    v = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", v); return v.reshape(-1, 3)


def reunit():
    """Un maillage par atlas et par groupe mobile ; les normales des coins doivent rester les memes."""
    G = {}
    for o in TOUT:
        if o["atlas"] in JEUX: G.setdefault((o["atlas"], o["os"], marque(o)), []).append(o)
    R = [o for o in TOUT if o["atlas"] not in JEUX]
    for (l, g, mq), P in sorted(G.items()):
        P.sort(key=lambda o: o.name); av = np.concatenate([normales(o.data) for o in P]); at, os_ = l, g
        for o in bpy.data.objects: o.select_set(False)
        for o in P: o.hide_set(False); o.hide_render = False; o.data.uv_layers.active = o.data.uv_layers["UVMap"]; o.select_set(True)
        bpy.context.view_layer.objects.active = P[0]
        if len(P) > 1: bpy.ops.object.join()
        o = P[0]; o.name = "LOT_%s_%s%s" % (l, g, "_MARQUES" if mq else ""); o["atlas"], o["os"], o["sans_ombre"] = at, os_, int(mq); o.data.uv_layers.active = o.data.uv_layers["UVMap"]; ap = normales(o.data); d = np.sort(np.round(av @ [1, 7, 49], 2)) - np.sort(np.round(ap @ [1, 7, 49], 2)) if len(av) == len(ap) else np.array([9.0])
        if np.abs(d).max() > .3 or np.mean(np.abs(d) > .05) > .002: print("  ATTENTION normales changees par la reunion :", o.name, len(av), len(ap), "ecart max %.2f, part %.4f" % (np.abs(d).max(), np.mean(np.abs(d) > .05)))
        R.append(o)
    print("%d pieces reunies en %d maillages, %.0f s" % (len(TOUT), len(R), CU.time.time() - CU.T0), flush=True); return R


TOUT = reunit()
for L in LETTRES:
    nom, taille = JEUX[L]; objs = [o for o in TOUT if o["atlas"] == L]; lots = []
    for e in sorted({ensemble(o) for o in objs}):
        ombres = [o for o in TOUT if e in (ensemble(o), SEULS.get(ensemble(o))) and not o.name.startswith("PHARE_GLACE") and not o.get("sans_ombre")]
        for mq in (0, 1): lots.append(([o for o in objs if ensemble(o) == e and o.get("sans_ombre", 0) == mq], ombres))
    lots = [l for l in lots if l[0]]
    if objs:
        CU.jeu(D, nom, taille, objs, lots, 2.0 if L == "R" else 3.0, PASSES or ("COULEUR", "ORM", "NORMALE", "AO", "FINITION", "POSITION", "ORIENT"))
print("cuisson finie en %.0f s" % (CU.time.time() - CU.T0))
