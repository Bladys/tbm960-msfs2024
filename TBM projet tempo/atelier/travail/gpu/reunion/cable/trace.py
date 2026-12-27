# -*- coding: utf-8 -*-
"""Calcule les formes du cable (branche, repos, trajectoire, range) et les ecrit en tables dans trace.npz ; ecrit.py en fait mouv_gpu_cable.py. scipy, hors de Blender."""
import sys, time; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "gpu", W + "commun", W + "travail/gpu/reunion/cable"]
import numpy as np, cotes_gpu as G
from tige import *; from dessin2d import croquis
OUT = W + "travail/gpu/reunion/cable/"; RB = .860; EC = .860                              # hauteur de l'axe d'un brin pose ; demi-ecart des deux brins
LF, LC, LCF = 9.4, 12.0, 9.0; NOS = 20; PASO = 2000 / 25.4 / (NOS - 1); NFIX = 38; NTOT = NFIX + NOS - 1; SUB = 3; h = PASO / SUB; LTOT = NTOT * PASO; print("pas des os %.3f, longueur du cable %.1f in (%.2f m) + fiche" % (PASO, LTOT, LTOT * .0254))
Z = G.Z_PRISE; P = G.PRISE; X_F = np.array([.795, .600, -.086]); X_F -= (X_F @ Z) * Z; X_F /= np.linalg.norm(X_F); R_PRISE = np.stack([X_F, np.cross(Z, X_F), Z], 1)
D_IN = -1.60; D_BRO = D_IN + G.COURSE_FICHE; D_PRE = 6.5; BC = 4.6
bout = P + (D_IN + LF) * Z; b = G.SORTIE_CABLE["bouche"]; A = G.pt(b[2], b[1], b[0]); D0 = np.array([0, -.72, .69]) / np.hypot(.72, .69)
# ------------------------------------------------------------------ 1. cable branche, en entier
S = np.array([A, A + 5 * D0, (-1.5, 13, 10.0), (-6, 3, 15.5), (-15, RB, 20.5), (-29, RB, 24.0), (-44, RB, 20), (-53.5, RB, 7), (-55, RB, -10), (-52, RB, -27), (-55, RB, -43), (-66, RB, -54.5), (-81, RB, -56), (-94, RB, -51.0), (-106, 1.2, -47), (-116, 6, -47.6), bout + 13 * np.array([.42, -.90, .06]), bout])
def pare(X):
    g = np.zeros_like(X); m = (X[:, 1] > 14.8) & (X[:, 1] < 24.2) & (np.abs(X[:, 0]) < 25); p = np.where(m, np.minimum(X[:, 2] - 2.75, 0), 0); g[:, 2] = 40 * p; return 20 * (p ** 2).sum(), g
def branche():
    X, L = lisse_pts(S, h); n = NTOT * SUB; X, _ = lisse_pts(S, L / n); print("trace %.1f, voulu %.1f" % (L, LTOT)); t = Tige(X, LC=LCF, r=RB); t.h = h; t.Ta = D0; t.Tb = -Z; t.Xb = bout; t.X0 = A; t.obst = pare; Y = t.resout(tours=8, it=4000); R = courbure(Y, h); po = np.nonzero(Y[:, 1] < RB + .03)[0]; print("branche : fin %.3f, rayon mini %.1f, bas %.3f, au sol de %.0f a %.0f in" % (np.linalg.norm(Y[-1] - bout), R.min(), Y[:, 1].min(), po[0] * h, po[-1] * h)); return Y
# ------------------------------------------------------------------ rotations
def quat(R):
    q = np.empty(4); t = np.trace(R); i = int(np.argmax([t, R[0, 0], R[1, 1], R[2, 2]]))
    if i == 0: q[:] = 1 + t, R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]
    else: a = i - 1; b, c = (a + 1) % 3, (a + 2) % 3; q[0] = R[c, b] - R[b, c]; q[1 + a] = 1 + R[a, a] - R[b, b] - R[c, c]; q[1 + b] = R[b, a] + R[a, b]; q[1 + c] = R[c, a] + R[a, c]
    return q / np.linalg.norm(q)
def mat(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
def slerp(a, b, t): d = a @ b; b = b if d > 0 else -b; o = np.arccos(min(1, abs(d))); return a if o < 1e-6 else (np.sin((1 - t) * o) * a + np.sin(t * o) * b) / np.sin(o)
def hermite(t, p0, p1, m0, m1): return (2 * t ** 3 - 3 * t * t + 1) * p0 + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * p1 + (t ** 3 - t * t) * m1
def axe(v):
    """distance de la face avant a l'embouchure, sur l'axe de la prise, v de .55 a 1"""
    if v <= .8: return hermite((v - .55) / .25, D_PRE, D_BRO, -26 * .25, -15 * .25)
    return hermite((v - .8) / .2, D_BRO, D_IN, -15 * .2, 0)
class Fiche:
    def __init__(s, E0, tE): s.E0 = E0; s.Z0 = -tE; X0 = np.cross(-s.Z0, [0, 1, 0]); s.R0 = np.stack([X0, np.cross(s.Z0, X0), s.Z0], 1); s.q0 = quat(s.R0); s.q1 = quat(R_PRISE); print("rotation totale %.0f deg" % (2 * np.degrees(np.arccos(abs(s.q0 @ s.q1)))))
    def __call__(s, v):
        """matrice de la fiche : origine au centre de la face avant, Z vers le cable, X vers la douille negative"""
        C0 = s.E0 - (LF - BC) * s.Z0; C1 = P + (D_PRE + BC) * Z; R = mat(slerp(s.q0, s.q1, G.lisse(v, .06, .52)))
        if v >= .55: C = P + (axe(v) + BC) * Z
        else: t = v / .55; C = hermite(t, C0, C1, 0 * Z, -26 * .55 * Z) + np.array([2.5, 4.2, -1.0]) * np.sin(np.pi * t) ** 2 * (1 - .45 * t)
        M = np.eye(4); M[:3, :3] = R; M[:3, 3] = C - BC * R[:, 2]; return M
# ------------------------------------------------------------------ reperes le long d'une courbe
def tang(X): T = np.gradient(X, axis=0); T[0] = X[1] - X[0]; T[-1] = X[-1] - X[-2]; return T / np.linalg.norm(T, axis=1)[:, None]
def tourne(v, u, a): return v * np.cos(a) + np.cross(u, v) * np.sin(a) + u * (u @ v) * (1 - np.cos(a))
def transporte(X, T, n0):
    """repere sans torsion (double reflexion)"""
    N = [n0 - (n0 @ T[0]) * T[0]]; N[0] /= np.linalg.norm(N[0])
    for i in range(len(X) - 1):
        v1 = X[i + 1] - X[i]; c1 = v1 @ v1; rl = N[i] - 2 / c1 * (v1 @ N[i]) * v1; tl = T[i] - 2 / c1 * (v1 @ T[i]) * v1; v2 = T[i + 1] - tl; c2 = v2 @ v2; n = rl - (2 / c2 * (v2 @ rl) * v2 if c2 > 1e-14 else 0); n -= (n @ T[i + 1]) * T[i + 1]; N.append(n / np.linalg.norm(n))
    return np.array(N)
if __name__ == "__main__":
    Y = branche(); J = Y[NFIX * SUB].copy(); TJ = Y[NFIX * SUB + 1] - Y[NFIX * SUB - 1]; TJ[1] = 0; TJ /= np.linalg.norm(TJ); N = (NOS - 1) * SUB; print("jonction", np.round(J, 2), "tangente", np.round(TJ, 3), "rayon", courbure(Y, h)[NFIX * SUB - 1].round(1))
    # 2. repos : suit le trace branche puis tourne vers l'arriere
    s1, tf = 30.0, np.radians(258.0); C = Y[NFIX * SUB:].copy(); C[:, 1] = RB; q = np.arange(N + 1) * h; T = np.diff(C, axis=0); th = np.unwrap(np.arctan2(T[:, 2], T[:, 0])); sm = (q[1:] + q[:-1]) / 2; t1 = np.interp(s1, sm, th); tf = t1 + (tf - t1 + np.pi) % (2 * np.pi) - np.pi; u = np.clip((sm - s1) / (N * h - 3 - s1), 0, 1); th = np.where(sm < s1, th, t1 + (tf - t1) * (u - np.sin(2 * np.pi * u) / (2 * np.pi))); C = J + np.vstack([[0, 0, 0], h * np.cumsum(np.stack([np.cos(th), 0 * th, np.sin(th)], 1), 0)]); C[:, 1] = RB; tE = np.array([np.cos(tf), 0, np.sin(tf)])
    E0 = np.array([C[-1, 0], .955, C[-1, 2]]); F = Fiche(E0, tE); COINS = np.array([(x, y, z) for z in (0, 4.3) for x in (-1.49, 1.49) for y in (-.66, .66)] + [(x, y, z) for z in (4.3, 5.2, 7, 7.8) for x in (-1.9, 2.1) for y in (-.937, .937)] + [(x, y, LF) for x in (-1.5, 1.5) for y in (-.7, .7)])
    t = Tige(C, LC=LC, r=RB, mu=.6, eps=.2); t.h = h; t.Ta = TJ; t.X0 = np.array([J[0], RB, J[2]]); t.Xb = E0; t.Tb = tE; REP = t.resout(tours=6, it=3000); print("repos : ecart au trace voulu %.2f, bas %.3f, fiche %s vers %s" % (np.linalg.norm(REP - C, axis=1).max(), REP[:, 1].min(), np.round(E0, 1), np.round(tE, 2)))
    # 3. equilibres successifs
    V = np.linspace(0, 1, 51); t.ref = REP.copy(); t.pose_ = REP[:, 1] < RB + .06; K = []; t0 = time.time()
    for v in V:
        M = F(v); t.Xb = M[:3, 3] + LF * M[:3, 2]; t.Tb = -M[:3, 2]
        for _ in range(2): X = t.resout(tours=5, it=1500)
        K.append(X.copy()); t.ref = X.copy(); t.pose_ = X[:, 1] < RB + .06
    K = np.array(K); print("%.1f s ; rayon mini %.1f ; bas %.3f ; fiche au plus bas %.3f" % (time.time() - t0, min(courbure(x, h).min() for x in K), K[:, :, 1].min(), min(G.applique(F(v), COINS)[:, 1].min() for v in V))); K[:, :, 1] = np.maximum(K[:, :, 1], RB)
    # 4. orientation de la paire de brins : posee a plat au sol, puis dans le plan des douilles a la fiche
    NN, PSI, prec = [], [], 0.0
    for v, X in zip(V, K):
        T = tang(X); T[0] = TJ; T[-1] = -F(v)[:3, 2]; n0 = np.cross(TJ, [0, 1, 0]); Q = transporte(X, T, n0); xf = F(v)[:3, 0]; psi = np.arctan2(np.cross(Q[-1], xf) @ T[-1], Q[-1] @ xf); psi = prec + (psi - prec + np.pi) % (2 * np.pi) - np.pi; prec = psi
        s = np.arange(N + 1) * h; lev = np.nonzero(X[:, 1] > RB + .30)[0]; s0 = s[lev[0]] if len(lev) and v > 0 else s[-1] - 6
        for _ in range(12):
            w = np.clip((s - s0) / (s[-1] - 2.0 - s0), 0, 1); w = w * w * (3 - 2 * w); n = np.array([tourne(a, u_, psi * k) for a, u_, k in zip(Q, T, w)]); bas = X[:, 1] - np.abs(n[:, 1]) * EC
            if bas.min() > RB - .03 or s0 > s[-1] - 12: break
            s0 += 1.5
        NN.append(n); PSI.append(psi * w)
        if int(round(v * 50)) % 5 == 0: print("v %.2f torsion a la fiche %5.0f deg, debut a %.0f in, brin le plus bas %.3f" % (v, np.degrees(psi), s0, bas.min() - RB + .011))
    NN = np.array(NN); np.savez(OUT + "trace.npz", FIXE=Y[:NFIX * SUB + 1], REP=REP, V=V, K=K, NN=NN, PSI=np.array(PSI), MF=np.array([F(v) for v in V]), TJ=TJ, E0=E0, tE=tE, h=h, SUB=SUB, NFIX=NFIX, NOS=NOS)
    col = lambda i: (int(255 * i / 50), 60, int(255 * (1 - i / 50))); croquis(OUT + "essais/trace.png", [(Y, (0, 0, 0)), (REP, (0, 0, 255))] + [(K[i], col(i)) for i in range(0, 51, 5)] + [(np.array([F(V[i])[:3, 3], F(V[i])[:3, 3] + LF * F(V[i])[:3, 2]]), (0, 150, 0)) for i in range(0, 51, 5)], [(J, (0, 160, 0))])
