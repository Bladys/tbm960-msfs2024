# -*- coding: utf-8 -*-
"""Cuit les textures d'une famille depuis ens1.blend : couleur, rugosite et metal, normales, occlusion, finitions, positions, orientation.
blender --background --python cuire.py -- <dossier de travail> [lettres d'atlas] [cartes, par exemple AO,FINITION]        ATLAS=1024 pour un essai rapide

Les pieces d'un meme groupe mobile sont reunies en un seul maillage (cuisson bien plus rapide, et la crasse se loge aussi dans l'angle entre deux pieces). L'occlusion se cuit
ouvrant par ouvrant : la coque ne garde pas l'ombre d'une porte qui s'ouvre. Vitrages (V), pieces lumineuses (L) et etiquettes (E) n'ont pas de carte cuite.
Les pieces propres a un seul cote (cote = g ou d) ne s'ombrent pas entre elles : elles occupent la meme place sur deux ailes differentes."""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemin, file_attente, famille as FA, finitions
finitions.F.update(getattr(FA, "FINITIONS", {}))
import bpy
import numpy as np
import cuisson as CU, mouvement as K
CU.GRAIN.update(getattr(FA, "GRAIN", {})); CU.ARRONDI.update(getattr(FA, "ARRONDI", {}))

ARGS = sys.argv[sys.argv.index("--") + 1:]; D = ARGS[0]; JEUX = {l: (n.lower(), min(t, CU.TA) if CU.TA < 4096 else t) for l, n, t in FA.ATLAS}; LETTRES = ARGS[1] if len(ARGS) > 1 else "".join(JEUX); PASSES = ARGS[2].split(",") if len(ARGS) > 2 else None
SOCLES = set(getattr(FA, "SOCLES", (FA.RACINE,))) | {FA.RACINE}; SEULS = tuple(getattr(FA, "SEULS", ())); DEBUTS = tuple(getattr(FA, "LEVIERS", ())); LEVIERS = {g for g in K.GROUPES if DEBUTS and g.startswith(DEBUTS)}
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "ens1.blend"))
for o in [o for o in bpy.data.objects if o.type == "MESH" and (o.get("atlas") in ("E", "H", "N") or not len(o.data.polygons))]: bpy.data.objects.remove(o)
for m in [m for m in bpy.data.materials if m.name.startswith("decor_") or (not m.users)]: bpy.data.materials.remove(m)
CU.prepare(D, []); TOUT = [o for o in bpy.data.objects if o.type == "MESH"]


def ensemble(o):
    """Ouvrant auquel appartient la piece : premier groupe mobile sous le socle."""
    g = o["os"]
    if g in K.CHAINES or g in SOCLES or (SEULS and g.startswith(SEULS)): return g
    while K.GROUPES[g]["parent"] not in SOCLES and K.GROUPES[g]["parent"] is not None: g = K.GROUPES[g]["parent"]
    return g


def normales(me):
    v = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", v); return v.reshape(-1, 3)


def reunit():
    """Un maillage par atlas, groupe mobile et cote ; les normales des coins doivent rester les memes."""
    G = {}
    for o in TOUT:
        if o["atlas"] in JEUX: G.setdefault((o["atlas"], o["os"], o.get("cote", "")), []).append(o)
    R = [o for o in TOUT if o["atlas"] not in JEUX]
    for (l, g, c_), P in sorted(G.items()):
        P.sort(key=lambda o: o.name); av = np.concatenate([normales(o.data) for o in P])
        for o in bpy.data.objects: o.select_set(False)
        for o in P:
            o.hide_set(False); o.hide_render = False; o.data.uv_layers.active = o.data.uv_layers["UVMap"]; o.select_set(True)
            for c in [c.name for c in o.data.uv_layers if c.name not in ("UVMap", "TISSU")]: o.data.uv_layers.remove(o.data.uv_layers[c])
        bpy.context.view_layer.objects.active = P[0]
        if len(P) > 1: bpy.ops.object.join()
        o = P[0]; o.name = "LOT_%s_%s_%s" % (l, g, c_); o["atlas"], o["os"], o["cote"] = l, g, c_; o.data.uv_layers.active = o.data.uv_layers["UVMap"]; ap = normales(o.data); d = np.sort(np.round(av @ [1, 7, 49], 2)) - np.sort(np.round(ap @ [1, 7, 49], 2)) if len(av) == len(ap) else np.array([9.0])
        if np.abs(d).max() > .3 or np.mean(np.abs(d) > .05) > .002: print("  ATTENTION normales changees par la reunion :", o.name, len(av), len(ap), "ecart max %.2f, part %.4f" % (np.abs(d).max(), np.mean(np.abs(d) > .05)))
        R.append(o)
    print("%d pieces reunies en %d maillages, %.0f s" % (len(TOUT), len(R), CU.time.time() - CU.T0), flush=True); return R


TOUT = reunit(); AUTRE = {"g": "d", "d": "g"}
for L in LETTRES:
    nom, taille = JEUX[L]; objs = [o for o in TOUT if o["atlas"] == L]
    if not objs: continue
    lots = []
    for e in sorted({(ensemble(o), o.get("cote", "")) for o in objs}):
        voisins = [o for o in TOUT if ensemble(o) == e[0] and o["atlas"] in JEUX and (not e[1] or o.get("cote", "") != AUTRE[e[1]]) and (e[1] or not o.get("cote", ""))]; cibles = [o for o in objs if (ensemble(o), o.get("cote", "")) == e]
        lots += [([o for o in cibles if o["os"] not in LEVIERS], [o for o in voisins if o["os"] not in LEVIERS]), ([o for o in cibles if o["os"] in LEVIERS], voisins)]
    CU.jeu(D, nom, taille, objs, lots, getattr(FA, "DISTANCE_AO", 4.0), PASSES or ("COULEUR", "ORM", "NORMALE", "AO", "FINITION", "POSITION", "ORIENT"))
print("cuisson finie en %.0f s" % (CU.time.time() - CU.T0))
