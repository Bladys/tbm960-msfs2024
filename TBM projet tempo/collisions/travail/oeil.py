# oeil.py : portes vues d'un oeil reel (assis dedans, debout dedans ou dehors) ; part des pixels de la porte qu'un volume couvre.
#   python oeil.py            volumes de volumes.py (recalcules), avion visible des copies de essai
import os, subprocess, sys, time
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/collisions", "H:/TBM 980/TBM 960/TBM projet tempo/collisions/outils"]
import numpy as np, dessin, controle as c, volumes as v
from vue import RAY, TRAV
from gltf_np import Modele

def oeil(P, e, vers, ouv=35., n=360, nom="o"):
    e, vers = np.asarray(e, float), np.asarray(vers, float); d = vers - e; d /= np.linalg.norm(d); h = np.array([0., 1, 0]); r = np.cross(d, h); r /= np.linalg.norm(r); u = np.cross(r, d); g = np.tan(np.radians(ouv))
    R = np.stack([r, u, -d]); Q = ((P.reshape(-1, 3) - e) * .0254 @ R.T).reshape(-1, 9).astype(np.float32); f = os.path.join(TRAV, "%s_%d" % (nom, os.getpid()))
    with open(f + ".tri", "wb") as s: s.write(np.int32(len(Q)).tobytes()); s.write(Q.tobytes())
    np.ones(len(Q), np.uint8).tofile(f + ".drap"); open(f + ".cam", "wb").write(np.int32(1).tobytes() + np.float32([[0, 0, 0, 0, 0, -1, 1, 0, 0, g]]).tobytes())
    p = subprocess.run([RAY, "image", f + ".tri", f + ".drap", f + ".im", f + ".cam", "%dx%d" % (n, n), "4", "0"], capture_output=True, text=True, encoding="cp850"); assert p.returncode == 0, p.stderr
    X = np.fromfile(f + ".im", np.float32).reshape(n, n, 4)
    for q in (".tri", ".drap", ".cam", ".im"): os.remove(f + q)
    return X[..., 3] / .0254, X[..., 0].astype(int)

F = "TBM960_FUSELAGE"; T = {"PORTE_CABINE": 6.67, "PORTE_PILOTE": 5.33, "PORTE_COFFRE": 3.33, "ISSUE_SECOURS": 4.}
sol = lambda a: -54.0 + (a + 46.3) * (-.005345)
# titre, pose du fuselage, piece, [yeux]  ; debout dehors : oeil a 1,65 m du sol
CAS = [("fermees, dedans", {}, "PORTE_PILOTE_MESH", [(9.5, 22, -141), (-9.5, 22, -141), (0, 20, -165)]),
       ("fermees, dedans", {}, "PORTE_CABINE_MESH", [(0, 18, -200), (-12, 18, -222), (10, 12, -190), (0, 8, -240)]),
       ("fermees, dedans", {}, "ISSUE_MESH", [(0, 18, -182), (11, 15, -190), (10, 18, -165)]),
       ("ouvertes, dedans", T, "PORTE_PILOTE_MESH", [(9.5, 22, -141), (-9.5, 22, -141)]),
       ("ouvertes, dedans", T, "PORTE_CABINE_MESH", [(0, 18, -205), (-12, 18, -222), (10, 12, -190)]),
       ("ouvertes, dehors", T, "PORTE_PILOTE_MESH", [(75, sol(-140) + 65, -150), (60, sol(-140) + 65, -170), (80, sol(-100) + 65, -95)]),
       ("ouvertes, dehors", T, "PORTE_CABINE_MESH", [(85, sol(-215) + 65, -215), (65, sol(-215) + 65, -245), (70, sol(-215) + 65, -190)]),
       ("ouvertes, dehors", T, "PORTE_SOUTE_MESH", [(70, sol(-85) + 65, -85), (55, sol(-85) + 65, -60), (60, sol(-85) + 65, -115), (45, sol(-85) + 60, -85)]),
       ("ouvertes, dehors", T, "ISSUE_MESH", [(-75, sol(-180) + 65, -200), (-70, 30, -180)])]

def scene(pose, vol):
    (P, N, L), (K0, M0, LK0) = dessin.assemble((F,), {F: pose}); m = Modele("%s/%s_LOD0.gltf" % (dessin.ESSAI, F)); noms = [n["name"] for n in m.N]; an = {a["name"] for a in m.j["animations"]}; W1 = m.mondes({k: t for k, t in pose.items() if k in an}); S, Q, LK = [], [], []
    for x in vol:                                       # volume recalcule, porte par son noeud dans la pose voulue
        i = noms.index(x["porteur"]); W0 = m.mondes({k: t for k, t in x["pose"].items() if k in an})[i]; A = W1[i] @ np.linalg.inv(W0); V = np.c_[x["V"] * .0254, np.ones(len(x["V"]))] @ A.T; S.append(V[:, :3][x["F"]] / .0254); Q.append(np.full(len(x["F"]), len(LK))); LK.append(x["nom"])
    return P, N, L, np.concatenate(S), np.concatenate(Q), LK

def tout(seul=None, dit=True):
    vol = v.volumes(F); G = {}; Z = {}
    for t, pose, me, yeux in CAS:
        if seul and seul not in me: continue
        k = tuple(sorted(pose.items())); G[k] = G.get(k) or scene(pose, vol); P, N, L, K, M, LK = G[k]; j = [i for i, x in enumerate(L) if x[1] == me]; ici = np.isin(N, j); ce = (P[ici].reshape(-1, 3).min(0) + P[ici].reshape(-1, 3).max(0)) / 2; R = []
        for e in yeux:
            de = np.linalg.norm(P[ici].reshape(-1, 3) - ce, axis=1).max(); ouv = min(60, np.degrees(np.arctan(de / max(np.linalg.norm(ce - np.array(e)), 1))) + 3); D, U = oeil(P, e, ce, ouv); E, X = oeil(K, e, ce, ouv); m = (U >= 0) & ici[np.maximum(U, 0)]; h = m & (X >= 0) & (E < D - .05); q = {}
            for z in np.unique(M[X[h]]) if h.any() else (): q[LK[z][11:]] = round(100 * float((M[X[h]] == z).sum() / m.sum()), 1)
            R.append((100 * h.sum() / max(m.sum(), 1), int(m.sum()), q))
        Z[t, me] = [r[0] for r in R]
        if dit: print("  %-17s %-18s %s" % (t, me, " | ".join("oeil (%d, %d, %d) : %4.1f %% de %d px %s" % (*e, *r) for e, r in zip(yeux, R))), flush=True)
    return Z

if __name__ == "__main__":
    t0 = time.time(); tout(*sys.argv[1:2]); print("%.0f s" % (time.time() - t0))
