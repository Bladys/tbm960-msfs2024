# -*- coding: utf-8 -*-
"""Quelles faces du moteur, de son entourage et du capot peut-on voir, capot ferme, entrouvert ou ouvert ? Meme calcul que faces_vues.py (vus.exe).
bl vues_moteur.py <TBM960_MOTEUR.blend ou moteur1.blend> [sortie.npz|-] [pieces=TRESSES,BATI_MOTEUR] [fils=5] [n1=64] [n2=600]
Affiche, par piece : triangles, part jamais vue, et ce qu'on gagnerait a ne pas la modeler. Une face vue de dos ne compte pas, comme dans le jeu."""
import sys, os, subprocess, time, math
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(os.path.dirname(ICI), "avion", "src"); sys.path.insert(0, S)
import bpy
import numpy as np
from mathutils import Matrix
import articulations as AR
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A[1:] if "=" in a); SORTIE = next((a for a in A[1:] if "=" not in a), "-"); T0 = time.time()
bpy.ops.wm.open_mainfile(filepath=A[0]); SC = bpy.context.scene; SRC = {o.name: o for o in bpy.data.objects if o.type == "MESH" and "os" in o}; ART = AR.liste(SC["portes"]) if "portes" in SC else {}
if not ART: print("ATTENTION : pas de table d'articulation dans ce fichier, capot ferme seulement (prendre TBM960_MOTEUR.blend)")


def lis(col, prop, k, t=np.float32):
    a = np.zeros(len(col) * k, t); col.foreach_get(prop, a); return a.reshape(-1, k) if k > 1 else a


def pose(o, k):
    n = o.get("os"); M = Matrix()
    while n in ART:
        d = ART[n]; R = d["repos"]; M = R @ Matrix.Rotation(math.radians(d["angle"]) * k, 4, "Z") @ Matrix.Translation((0, 0, d.get("course", 0) * .0254 * k)) @ R.inverted() @ M; n = d["parent"]
    return np.array(M)


P = {}
for n, o in SRC.items():
    me = o.data; me.calc_loop_triangles(); P[n] = (lis(me.vertices, "co", 3).astype(float), lis(me.loop_triangles, "vertices", 3, np.int32), lis(me.loop_triangles, "polygon_index", 1, np.int32), len(me.polygons))
noms = list(P); deb = np.cumsum([0] + [len(P[n][1]) for n in noms]); VU = np.zeros(deb[-1], np.uint8); PORTE = np.zeros(deb[-1], np.uint8); choix = O.get("pieces", "").split(",") if O.get("pieces") else None
drap = np.concatenate([np.full(len(P[n][1]), (2 if SRC[n].get("atlas") in ("G",) else 0) | (4 if choix is None or n in choix else 0), np.uint8) for n in noms])
# yeux tout pres du capot ouvert, des deux cotes, a hauteur d'homme et accroupi : points Blender en metres (x, -z, y)
X = [(c * x, a, y) for c in (1, -1) for x in (.75, 1.1, 1.7) for y in (-.7, -.2, .35, .8) for a in (.1, .6, 1.1, 1.6, 2.1)] + [(x, -.9, y) for x in (-.5, 0, .5) for y in (-.6, 0, .5)]; X = np.array(X, np.float32); tmp = os.path.join(os.path.dirname(A[0]), "vues_moteur.tmp")
for n1, n2 in ((int(O.get("n1", 64)), 0), (0, int(O.get("n2", 600)))):
    for nom, k in (("ferme", 0.0), ("ouvert", 1.0), ("entrouvert", .5)) if ART else (("ferme", 0.0),):
        T = np.concatenate([((P[n][0] @ (M := pose(SRC[n], k))[:3, :3].T) + M[:3, 3])[P[n][1]] for n in noms]).astype(np.float32); d = drap.copy(); d[VU > 0] &= 251
        open(tmp + ".tri", "wb").write(np.int32(len(T)).tobytes() + T.tobytes()); d.tofile(tmp + ".drap"); open(tmp + ".pts", "wb").write(np.int32(len(X)).tobytes() + X.tobytes())
        r = subprocess.run([os.path.join(ICI, "vus.exe"), "vus", tmp + ".tri", tmp + ".drap", tmp + ".oct", str(n1), str(n2), O.get("fils", "5"), tmp + ".pts"], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr
        VU = np.maximum(VU, np.fromfile(tmp + ".oct", np.uint8)); print("%-10s %s" % (nom, r.stdout.strip().split("\n")[-1]), flush=True)
for x in (".tri", ".drap", ".pts", ".oct"): os.remove(tmp + x)
R = {}; L = []
for i, n in enumerate(noms):
    if choix and n not in choix: continue
    v = VU[deb[i]:deb[i + 1]] > 0; g = np.zeros(P[n][3], bool); np.logical_or.at(g, P[n][2], v); R[n] = g; L.append((len(v), int((~v).sum()), n))
for t, c, n in sorted(L, key=lambda x: -x[1])[:60]: print("  %-26s %7d triangles  %6d jamais vus (%2.0f %%)" % (n, t, c, 100 * c / max(t, 1)))
print("TOTAL %d triangles, %d jamais vus (%.0f %%), %.0f s" % (sum(x[0] for x in L), sum(x[1] for x in L), 100 * sum(x[1] for x in L) / max(1, sum(x[0] for x in L)), time.time() - T0), flush=True)
if SORTIE != "-": np.savez_compressed(SORTIE, **R)
