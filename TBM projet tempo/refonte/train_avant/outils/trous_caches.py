# -*- coding: utf-8 -*-
"""Les faces retirees du train laissent-elles un trou visible ? Photos simulees au hasard, de tout pres (20 cm a 1,5 m), differentes de celles du calcul : chaque pixel dit s'il tombe sur une face retiree.
python trous_caches.py <dossier de l'essai> [photos par etat, 40] [graine, 977]        (sans Blender ; lit cachees_tout.npz, ecrit par construire_train.py)
Etats : pose, mi-course, braque a gauche et a droite, rentre, sorti detendu, comprime."""
import sys, os, subprocess, time
sys.dont_write_bytecode = True
MOI = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(MOI, "..", "..", "avion", "src"); sys.path.insert(0, SRC)
import numpy as np
for _m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"):
    if _m not in sys.modules:
        from unittest.mock import MagicMock
        sys.modules[_m] = MagicMock()
import cotes_train as K
D = sys.argv[1]; NB = int(sys.argv[2]) if len(sys.argv) > 2 else 40; h = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 977); IN = .0254; EXE = os.path.join(MOI, "vus_train.exe"); L, H = 720, 540
Z = np.load(os.path.join(D, "cachees_tout.npz")); T, n, g, noms, os_ = Z["tri"].astype(float), Z["n"], Z["garde"], Z["noms"], Z["os"]; piece = np.repeat(np.arange(len(n)), n); E = np.load(os.path.join(MOI, "..", "ecrans.npz"))["P"].astype(float); print("%d triangles, %d retires, %d d'ecran" % (len(T), (~g).sum(), len(E)))
verre = np.array([str(x).startswith(("PHARE_GLACE", "PHARE_MARQUAGE", "ETIQUETTE_")) for x in noms])[piece]; tmp = os.path.join(D, "trous_tmp_%d" % os.getpid()); som = np.zeros(len(noms), int); tr = np.zeros(len(T), int); tot = trou = 0; pires = []
drap = np.concatenate([np.where(verre, 2, 0), np.zeros(len(E), int)]).astype(np.uint8)
for nom, e in (("pose", (1, 0, 0, 0)), ("mi-course", (.5, None, 0, 40)), ("braque a gauche", (1, 0, 28, 70)), ("braque a droite", (1, 0, -28, 200)), ("rentre", (0, None, 0, 0)), ("detendu", (1, None, 0, 100)), ("comprime", (1, K.ECRASEMENT, 0, 10))):
    M = K.etat(*e); W = np.concatenate([T[piece == k] @ M[str(os_[k])][:3, :3].T + M[str(os_[k])][:3, 3] for k in range(len(n))] + [E]) * IN; open(tmp + ".tri", "wb").write(np.int32(len(W)).tobytes() + W.astype(np.float32).tobytes()); drap.tofile(tmp + ".drap"); m = 0; t0 = time.time(); st = [0, 0]
    N = np.cross(W[:, 1] - W[:, 0], W[:, 2] - W[:, 0]); aire = np.linalg.norm(N, axis=1); N /= np.maximum(aire, 1e-12)[:, None]; pr = np.where(np.r_[g & ~verre, np.zeros(len(E), bool)], np.sqrt(aire), 0); pr /= pr.sum(); essais = 0
    while m < NB and essais < NB * 12:
        essais += 1; k = h.choice(len(W), p=pr); c = W[k].mean(0); v = h.normal(size=3); v = N[k] + .9 * v / np.linalg.norm(v); v /= np.linalg.norm(v); d = h.uniform(.20, 1.5); o = c + v * d
        if o[1] > -.60 or (e[0] > .5 and o[1] < K.SOL * IN + .06) or o[1] < -2.2: continue                                     # sous le ventre, au-dessus du sol
        a = -v; r = np.cross(a, (0, 1, 0)); r /= max(np.linalg.norm(r), 1e-9); open(tmp + ".cam", "wb").write(np.int32(1).tobytes() + np.r_[o, a, r, .45].astype(np.float32).tobytes())
        p = subprocess.run([EXE, "image", tmp + ".tri", tmp + ".drap", tmp + ".im", tmp + ".cam", "%dx%d" % (L, H), "4", "0"], capture_output=True, text=True, encoding="cp850"); assert p.returncode == 0, p.stdout + p.stderr
        X = np.fromfile(tmp + ".im", np.float32).reshape(H, L, 4); q = X[..., 0].astype(int)
        if q[H // 2, L // 2] < 0 or X[H // 2, L // 2, 3] < d - .03: continue                                                    # la cible est masquee : l'oeil serait derriere ou dans une piece
        m += 1; q = q[(q >= 0) & (q < len(T))]; r_ = q[~g[q]]; tot += len(q); trou += len(r_); st[0] += len(q); st[1] += len(r_); tr += np.bincount(r_, minlength=len(T)); som += np.bincount(piece[r_], minlength=len(noms)); pires.append((len(r_) / max(len(q), 1), len(r_), nom, np.round(o / IN, 1).tolist(), np.round(c / IN, 1).tolist(), str(noms[piece[k]]) if k < len(T) else "ecran"))
    print("%-16s %3d photos : %7d pixels du train, %5d sur une face retiree (%.3f %%), %.0f s" % (nom, m, st[0], st[1], 100 * st[1] / max(st[0], 1), time.time() - t0), flush=True)
for x in (".tri", ".drap", ".cam", ".im"): os.remove(tmp + x)
print("total : %.4f %% des pixels" % (100 * trou / max(tot, 1))); print("pieces :", ", ".join("%s %d px (%d t)" % (noms[k], som[k], ((tr > 0) & (piece == k)).sum()) for k in np.argsort(-som)[:18] if som[k]))
for p in sorted(pires, key=lambda p: -p[1])[:10]: print("  %.2f %% %5d px  %-16s oeil %s cible %s (%s)" % (100 * p[0], *p[1:]))
np.savez_compressed(os.path.join(D, "trous_caches.npz"), pixels=tr)
