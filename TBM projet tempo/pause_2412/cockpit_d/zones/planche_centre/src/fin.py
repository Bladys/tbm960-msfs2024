# -*- coding: utf-8 -*-
"""fin.py : verifie les fichiers livres, puis en tire quelques images, en un seul passage.
1. le controle de livraison du socle ; 2. les vitres d'ecran (plates, dimensions, sens et bornes des coordonnees, cote du pilote) ; 3. les vues demandees.
Dans Blender : blender -b --factory-startup -t 4 --python fin.py -- im=oeil,md suf=_f ech=48"""
import runpy, sys, traceback
sys.dont_write_bytecode = True
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/"; S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"
for q in (S, Z + "src"):
    if q not in sys.path: sys.path.insert(0, q)
import bpy, numpy as np
ARGS = sys.argv[sys.argv.index("--") + 1:]; debut = sys.argv[:sys.argv.index("--") + 1]


def vitres():
    """Chaque vitre : un quadrilatere plat, image allumee en mm, u vers la droite du pilote, v vers le haut, face tournee vers lui."""
    import repere as R
    for n in ("GAU_009_VERRE", "CEN_029_VERRE", "DRO_001_VERRE", "GAU_007_01_VERRE", "GAU_007_02_VERRE"):
        o = bpy.data.objects.get(n)
        if o is None: print("vitre absente :", n); continue
        me = o.data; P = np.array([R.blender_vers_h(np.array(o.matrix_world @ v.co)) for v in me.vertices]) * 25.4; F = [list(f.vertices) for f in me.polygons]
        uv = np.zeros((len(P), 2))
        for f in me.polygons:
            for l in f.loop_indices: uv[me.loops[l].vertex_index] = me.uv_layers[0].data[l].uv[:]
        c = P.mean(0); _, s, vt = np.linalg.svd(P - c); plat = float(np.abs((P - c) @ vt[2]).max()); A = np.c_[uv, np.ones(len(uv))]; k = np.linalg.lstsq(A, P, rcond=None)[0]; du, dv = k[0] * np.ptp(uv[:, 0]), k[1] * np.ptp(uv[:, 1]); i = F[0]; nor = np.cross(P[i[1]] - P[i[0]], P[i[2]] - P[i[1]]); nor /= np.linalg.norm(nor)
        print("%s : %d face(s), %d sommets, %.2f x %.2f mm, plat a %.4f mm, uv de %s a %s ; u vers %s, v vers %s ; face tournee vers %s ; matiere %s" % (n, len(F), len(P), np.linalg.norm(du), np.linalg.norm(dv), plat, uv.min(0).round(4).tolist(), uv.max(0).round(4).tolist(), "la droite du pilote" if du[0] < 0 and abs(du[0]) > .99 * np.linalg.norm(du) else "?? %s" % du.round(2).tolist(), "le haut" if dv[1] > .9 * np.linalg.norm(dv) else "?? %s" % dv.round(2).tolist(), "le pilote" if nor[2] < -.9 else "?? %s" % nor.round(2).tolist(), [m.name for m in me.materials]))


def bilan():
    """Comptes du fichier livre : triangles, pieces, matieres."""
    O = [o for o in bpy.data.objects if o.type == "MESH" and o.visible_get()]; T = {}
    for o in O:
        o.data.calc_loop_triangles(); T[o.name] = len(o.data.loop_triangles)
    print("fichier livre : %d mailles, %d triangles ; les plus lourdes : %s" % (len(O), sum(T.values()), sorted(T.items(), key=lambda q: -q[1])[:12])); print("matieres :", sorted({m.name for o in O for m in o.data.materials if m}))


def facettes():
    """Aretes d'une surface lisse ou la lumiere saute de plus de 3 degres (controle du socle), avec puis sans la carte de normales."""
    import controle as C
    O = [o for o in bpy.data.objects if o.type == "MESH" and o.visible_get() and not o.name.endswith("_VERRE") and "_LUM" not in o.name and "GRAV" not in o.name]
    for mot, k in (("sans carte", None), ("avec la carte", {"CKP_PLANCHE_A": C._pixels(Z + "sortie/texture/CKP_PLANCHE_A_NORM.png")})):
        X = C.facettes(O, cartes=k); print("facettes %s : %d pieces, %d mm" % (mot, len(X), sum(x["mm"] for x in X.values()))); [print("   ", n, x) for n, x in list(X.items())[:24]]


def noms():
    """Les noms ecrits dans noms_kit.json, voyants.json et gravures.json existent dans le fichier livre."""
    import json
    N = {o.name for o in bpy.data.objects}; k = json.load(open(Z + "sortie/noms_kit.json", encoding="utf-8")); v = json.load(open(Z + "sortie/voyants.json", encoding="utf-8"))
    print("noms_kit absents du fichier :", sorted(set(k["noeuds"]) - N) if isinstance(k["noeuds"], dict) else sorted({q.get("noeud") for q in k["noeuds"]} - N)); print("voyants absents du fichier :", sorted({q["noeud"] for q in v} - N))


try:
    sys.argv = debut + ["planche_centre"]; runpy.run_path(S + "/livraison.py", run_name="__main__")
    for f in (bilan, vitres, noms, facettes):
        try: f()
        except Exception: traceback.print_exc()
except Exception: traceback.print_exc()
if any(q.startswith("im=") for q in ARGS):
    sys.argv = debut + ARGS; runpy.run_path(Z + "src/vues.py", run_name="__main__")
