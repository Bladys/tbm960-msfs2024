# -*- coding: utf-8 -*-
"""Quelles faces retirees se voient quand meme ? Beaucoup de photos simulees a la fois, d'ou un oeil de joueur peut etre, dans neuf etats du mecanisme.
python rappelle.py <dossier de l'essai> [photos par etat, 500] [graine] [ecrit=2500 : nombre de triangles rendus au plus]      (sans Blender ; lit cachees_tout.npz)
Avec "ecrit" : ajoute a train_avant/rendues.npy le centre (repere du groupe, 1/2000 pouce) des triangles retires qui se voient ; construire_train.py les garde desormais."""
import sys, os, subprocess, time
sys.dont_write_bytecode = True
MOI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(MOI, "..", "..", "avion", "src"))
import numpy as np
for _m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"):
    if _m not in sys.modules:
        from unittest.mock import MagicMock
        sys.modules[_m] = MagicMock()
import cotes_train as K
D = sys.argv[1]; NB = int(sys.argv[2]) if len(sys.argv) > 2 else 500; h = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 977); IN = .0254; EXE = os.path.join(MOI, "vus_train.exe"); COTE = 300
Z = np.load(os.path.join(D, "cachees_tout.npz")); T, n, g, noms, os_ = Z["tri"].astype(float), Z["n"], Z["garde"], Z["noms"], Z["os"]; piece = np.repeat(np.arange(len(n)), n); E = np.load(os.path.join(MOI, "..", "ecrans.npz"))["P"].astype(float); nt = len(T)
verre = np.array([str(x).startswith(("PHARE_GLACE", "PHARE_MARQUAGE", "ETIQUETTE_")) for x in noms])[piece]; tmp = os.path.join(D, "rappel_tmp_%d" % os.getpid()); drap = np.concatenate([np.where(verre, 2, np.where(g, 0, 8)), np.zeros(len(E), int)]).astype(np.uint8)
V = np.zeros(nt, np.int64); VT = np.zeros(nt, np.int64); tot = 0; print("%d triangles, %d retires" % (nt, (~g).sum()), flush=True)


def tire(C, cote):
    open(tmp + ".cam", "wb").write(np.int32(len(C)).tobytes() + np.array(C, np.float32).tobytes()); p = subprocess.run([EXE, "vues", tmp + ".tri", tmp + ".drap", tmp + ".v", tmp + ".cam", str(cote), "6"], capture_output=True, text=True, encoding="cp850"); assert p.returncode == 0, p.stdout + p.stderr
    c = next(f for f in (tmp + ".v.cam", tmp + ".v.cams") if os.path.exists(f)); return np.fromfile(tmp + ".v", np.int32), np.fromfile(c, np.int32).reshape(4, -1), p.stdout.strip()


for nom, e in (("pose", (1, 0, 0, 0)), ("mi-course", (.5, None, 0, 40)), ("un quart", (.25, None, 0, 90)), ("trois quarts", (.75, None, 0, 120)), ("braque a gauche", (1, 0, 28, 70)), ("braque a droite", (1, 0, -28, 200)), ("rentre", (0, None, 0, 0)), ("detendu", (1, None, 0, 100)), ("comprime", (1, K.ECRASEMENT, 0, 10))):
    t0 = time.time(); M = K.etat(*e); W = np.concatenate([T[piece == k] @ M[str(os_[k])][:3, :3].T + M[str(os_[k])][:3, 3] for k in range(len(n))] + [E]) * IN; open(tmp + ".tri", "wb").write(np.int32(len(W)).tobytes() + W.astype(np.float32).tobytes()); drap.tofile(tmp + ".drap")
    N = np.cross(W[:, 1] - W[:, 0], W[:, 2] - W[:, 0]); aire = np.linalg.norm(N, axis=1); N /= np.maximum(aire, 1e-12)[:, None]; pr = np.where(np.r_[g & ~verre, np.zeros(len(E), bool)], np.sqrt(aire), 0); pr /= pr.sum(); C = []; bas = max(K.SOL * IN + .06, -2.2) if e[0] > .5 else -2.2
    while len(C) < NB:
        k = h.choice(len(W), size=4000, p=pr); c = W[k].mean(1); v = h.normal(size=(4000, 3)); v = N[k] + .9 * v / np.linalg.norm(v, axis=1)[:, None]; v /= np.linalg.norm(v, axis=1)[:, None]; o = c + v * h.uniform(.20, 1.5, 4000)[:, None]; ok = (o[:, 1] < -.60) & (o[:, 1] > bas)
        for a, p in zip(-v[ok], o[ok]):
            r = np.cross(a, (0, 1, 0)); l = np.linalg.norm(r)
            if l > .02 and len(C) < NB: C.append(np.r_[p, a, r / l, .45])
    C = np.array(C); q, c, _ = tire(C, 60); bon = c[0] < .02 * 3600; C = C[bon]          # un oeil tombe dans une piece n'y verrait que des faces retirees
    q, c, s = tire(C, COTE); V += q[:nt]; VT += np.fromfile(tmp + ".v.trou", np.int32)[:nt]; tot += int(q[:nt].sum()); print("%-16s %3d photos : %d pixels sur une face retiree, dont %d laissent voir le fond, %d un creux ; %.0f s" % (nom, len(C), q[:nt][~g].sum(), c[2].sum(), c[3].sum(), time.time() - t0), flush=True)
for x in (".tri", ".drap", ".cam", ".v", ".v.cam", ".v.cams", ".v.trou"):
    if os.path.exists(tmp + x): os.remove(tmp + x)
r = (~g) & (V > 0); som = np.bincount(piece, np.where(g, 0, V), len(noms)).astype(int); print("total : %.4f %% des pixels du train ; %d triangles retires se voient, %d par 3 pixels ou plus" % (100 * V[~g].sum() / max(tot, 1), r.sum(), ((~g) & (V > 2)).sum()))
print("pieces :", ", ".join("%s %d px (%d t)" % (noms[k], som[k], (r & (piece == k)).sum()) for k in np.argsort(-som)[:20] if som[k]))
o = np.argsort(-VT); o = o[(~g[o]) & (VT[o] >= 6)]; c = np.cumsum(VT[o]); print("trous (fond x 4 + creux) : %d triangles ; les 500 premiers %.0f %%, 1000 %.0f %%, 2000 %.0f %%, 3000 %.0f %%" % (len(o), *(100 * c[min(k, len(c)) - 1] / VT[~g].sum() for k in (500, 1000, 2000, 3000))))
E_ = next((int(a[6:]) for a in sys.argv if a.startswith("ecrit=")), 0)
if E_:
    f = os.path.join(MOI, "..", "rendues.npy"); c = T[o[:E_]].mean(1); a = np.load(f) if os.path.exists(f) else np.zeros((0, 3)); a = np.r_[a, c]; np.save(f, a); print("rendues.npy : %d triangles" % len(a))
