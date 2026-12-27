# -*- coding: utf-8 -*-
"""monte.py (Blender) : relit travail/noeuds.npz, cree les objets dans H (exterieur a gauche, miroir a droite), pose les matieres. Options apres -- : volumes | detail | final."""
import sys, json, os, math, re
sys.dont_write_bytecode = True
Z = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/"; SOC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"
for p in (SOC, Z + "src"):
    if p not in sys.path: sys.path.insert(0, p)
import bpy
import numpy as np
import atelier as _AT
SORT = next((a[7:] for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if a.startswith("racine=")), Z)      # ou ECRIRE : jamais cockpit_d (le socle y ecrit tout seul par atelier.dossier)
def _dossier(zone, *p): d = os.path.join(SORT, *p) if zone == "sieges" else os.path.join("H:/interdit", zone); os.makedirs(d, exist_ok=True) if zone == "sieges" else None; return d
_AT.dossier = _dossier
from mathutils import Matrix
from atelier import *
import pieces as P, repere as R, matieres as MA, rendu as RE
T = next((a[8:] for a in sys.argv if a.startswith("travail=")), Z + "travail/"); IM = Z + "sortie/images/"; AXE_X = 12.3; arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def vers_H(V, cote=1): return (np.asarray(V, float) / 25.4 + np.array([AXE_X, 0, -140.0])) * np.array([cote, 1, 1])


def droite(n): return re.sub(r"_01(?=$|_[A-Z])", "_02", n)      # nom du jumeau de droite


def nom_cote(j, c):
    if j["noms"]: return j["noms"][0 if c > 0 else 1]
    return j["nom"] if c > 0 else droite(j["nom"])


def maille(A, j, cote=1, col="BAS", nom=None, une=None):
    n = j["nom"]; v, fi, fn, uv, no, m = (A[n + "|" + k] for k in ("v", "fi", "fn", "uv", "n", "m")); pv = R.h_vers_blender(vers_H(np.array(j["pivot"]), cote)); W = R.h_vers_blender(vers_H(v + np.array(j["pivot"]), cote)) - pv; no = no * np.array([cote, 1, 1]); st = np.r_[0, np.cumsum(fn)]
    if cote < 0: o = np.concatenate([np.arange(b - 1, a - 1, -1) for a, b in zip(st[:-1], st[1:])]); fi, uv, no = fi[o], uv[o], no[o]
    nom = nom or nom_cote(j, cote); me = bpy.data.meshes.new(nom); me.vertices.add(len(W)); me.vertices.foreach_set("co", W.astype(np.float32).ravel()); me.loops.add(len(fi)); me.loops.foreach_set("vertex_index", fi); me.polygons.add(len(fn)); me.polygons.foreach_set("loop_start", st[:-1].astype(np.int32)); me.polygons.foreach_set("loop_total", fn); me.update(calc_edges=True)
    u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", uv.astype(np.float32).ravel())
    if une: me.materials.append(bpy.data.materials.get(une) or bpy.data.materials.new(une)); me.polygons.foreach_set("material_index", np.zeros(len(fn), np.int32))
    else:
        for x in j["mats"]: me.materials.append(bpy.data.materials.get(x) or bpy.data.materials.new(x))
        me.polygons.foreach_set("material_index", m)
    me.polygons.foreach_set("use_smooth", np.ones(len(fn), bool)); me.validate(); me.update(); nb = R.dir_blender(no)
    if len(nb) == len(me.loops): me.normals_split_custom_set(nb.tolist())
    else: print("!! normales non posees", nom, len(nb), len(me.loops))
    a = bpy.data.objects.new(nom, me); coll(col).objects.link(a); a.matrix_world = Matrix.Translation(pv.tolist())
    if j["parent"]: a["attache"] = (j["parent"] if cote > 0 else droite(j["parent"])) if not j["noms"] else (droite(j["parent"]) if cote > 0 else j["parent"])
    return a


def tout(une=None, base="noeuds"):
    A = np.load(T + base + ".npz"); J = json.load(open(T + base + ".json")); O = []; tot = 0
    for j in J:
        for c in j["cotes"]: a = maille(A, j, c, une=une); O.append(a); n = sum(len(p.vertices) - 2 for p in a.data.polygons); tot += n; print("%-24s %6d triangles" % (a.name, n))
    print("total", tot, "triangles", flush=True); return O


def pilotes():
    """Noeuds PILOT_0 et PILOT_1 (figurines du jeu) : aux pieds, tournes vers le nez, jamais portes par un siege mobile."""
    for i, x in enumerate((AXE_X, -AXE_X)): e = bpy.data.objects.new("PILOT_%d" % i, None); e.empty_display_size = .1; coll("BAS").objects.link(e); e.location = R.h_vers_blender(np.array([x, -15.6, -140.0])).tolist()


def textes():
    """Gravures communes (CKP_GRAVURES) a partir de travail/textes.json."""
    import gravures as G
    g = G.Lot("sieges")
    for e in json.load(open(T + "textes.json", encoding="utf8")):
        M = np.array(e["M"]); k = {q: e[q] for q in ("noeud", "nuit", "n", "couleur") if e.get(q) is not None}
        if e["genre"] == "texte": g.texte(M, 0, 0, e["t"], e["h"], style=e.get("style", "normal"), etroit=e.get("etroit", 1.0), **k)
        else: g.dessin(M, 0, 0, e["t"], **k)
    g.ecrit(); g.pose()


def mouvements():
    for m in json.load(open(T + "mouvements.json", encoding="utf8")): P.note_mouvement(m["noeud"], m["genre"], m["axe"], m["pivot"], m["positions"], m["rappel"])
    P.ecrit_mouvements("sieges")


VUES = dict(avant=((-14, 16, -92), (6.5, 2, -139), 34), arriere=((-2, 26, -172), (9, 6, -140), 44), oeil=((11.4, 25.2, -135), (-11, 4, -133), 62), ensemble=((-1, 34, -84), (0, 2, -141), 46), chauffe=((4, 4, -112), (9.5, -8, -125), 30), boucle=((8, 12, -122), (12.3, -4.4, -136.1), 26), masque=((2, 24, -132), (-17.5, 27, -150), 40), dessous=((-2, -9, -108), (11, -12, -134), 44), epaule=((29, 25, -176), (17, 14.5, -150), 34), casque=((-2, 26, -132), (-18.4, 26.6, -149), 34), entier=((-20, 27, -84), (3, 3.5, -142), 40))
if __name__ == "__main__":
    vide(); import finitions as FI, controle; FI.finitions(); final = "final" in arg; O = tout("CKP_SIEGES" if final else None); pilotes(); textes(); mouvements(); MA.habille()
    if final: MA.texturee("CKP_SIEGES", dossier("sieges", "sortie", "texture"))
    if "controle" in arg: controle.tout("sieges")
    if "sortie" in arg: sauve(os.path.join(dossier("sieges", "sortie"), "sieges_bas.blend"))
    V = [a for a in arg if a in VUES]
    if V: RE.prepare("studio", int(os.environ.get("ECH", "40")), (int(os.environ.get("PX", "1000")),) * 2)
    for v in V: o, c, ch = VUES[v]; RE._camera(o, c, ch, d_lum=1.0); RE.fait(IM + "%s_%s.png" % (os.environ.get("PRE", "v1"), v))
    bpy.ops.wm.save_as_mainfile(filepath=Z + "travail/" + os.environ.get("PRE", "v1") + ".blend", compress=True)
