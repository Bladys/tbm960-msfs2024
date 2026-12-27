# -*- coding: utf-8 -*-
"""heurts.py : ou deux pieces se croisent (triangles contre aretes), pour une position donnee. Lit brouillon/pieces_0.npz."""
import json, os, sys, math, numpy as np
from cotes import *
ICI_ = os.path.dirname(os.path.abspath(__file__)) + "/../"
def lit(N=0):
    A = np.load(ICI_ + "brouillon/pieces_%d.npz" % N); r = {}
    for k, par, fins in json.loads(bytes(A["__j"]).decode()):
        n = A[k + "|n"]; o = np.r_[0, np.cumsum(n)]; f = A[k + "|f"]; T = [(f[a], f[a + i], f[a + i + 1]) for a, b in zip(o[:-1], o[1:]) for i in range(1, b - a - 1)]; M = A[k + "|M"]; r[k] = (app(M, A[k + "|v"]) * MM, np.array(T, int), par)
    return r
def mvt(m, x):
    """matrice (mm, repere H) du mouvement m a la valeur x"""
    a = np.array(m["axe"], float); a /= np.linalg.norm(a); W = np.eye(4)
    if m["genre"] == "translation": W[:3, 3] = a * x; return W
    t = math.radians(x); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K; p = np.array(m["pivot"], float) * MM; W[:3, :3] = R; W[:3, 3] = p - R @ p; return W
def bouge(V, *Ws):
    for W in Ws: V = V @ W[:3, :3].T + W[:3, 3]
    return V
def croise(V1, T1, V2, T2, eps=1e-6):
    """points ou les aretes de l'une percent les triangles de l'autre"""
    out = []
    for Va, Ta, Vb, Tb in ((V1, T1, V2, T2), (V2, T2, V1, T1)):
        E = np.unique(np.sort(np.vstack([Ta[:, [0, 1]], Ta[:, [1, 2]], Ta[:, [2, 0]]]), 1), axis=0); P, Q = Va[E[:, 0]], Va[E[:, 1]]; lo, hi = np.minimum(P, Q), np.maximum(P, Q); tl, th = Vb[Tb].min(1), Vb[Tb].max(1); g0, g1 = Vb.min(0), Vb.max(0); k = ((hi >= g0) & (lo <= g1)).all(1); P, Q, lo, hi = P[k], Q[k], lo[k], hi[k]
        k = ((th >= Va.min(0)) & (tl <= Va.max(0))).all(1); TT = Tb[k]; tl, th = tl[k], th[k]
        for a in range(0, len(P), 400):
            s = slice(a, a + 400); ov = ((hi[s][:, None] >= tl[None]) & (lo[s][:, None] <= th[None])).all(2); i, j = np.nonzero(ov)
            if not len(i): continue
            p, d = P[s][i], Q[s][i] - P[s][i]; A, B, C = Vb[TT[j, 0]], Vb[TT[j, 1]], Vb[TT[j, 2]]; e1, e2 = B - A, C - A; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-12; f = 1 / np.where(ok, det, 1); u = f * ((p - A) * h).sum(1); q = np.cross(p - A, e1); v = f * (d * q).sum(1); t = f * (e2 * q).sum(1); m = ok & (u > eps) & (v > eps) & (u + v < 1 - eps) & (t > eps) & (t < 1 - eps); out += list(p[m] + t[m, None] * d[m])
    return np.array(out).reshape(-1, 3)
def mouvements(): return {(m["noeud"], m["genre"], i): m for i, m in enumerate(json.load(open(ICI_ + "sortie/mouvements.json", encoding="utf-8")))}
if __name__ == "__main__":
    P = lit(0); MV = mouvements(); g = lambda n, ge, i=0: [m for k, m in MV.items() if k[0] == n and k[1] == ge][i]
    def dit(t, X, I=None):
        if not len(X): print(t, ": rien"); return
        Y = app(I, X / MM) if I is not None else X; print(t, ":", len(X), "points, de", Y.min(0).round(2).tolist(), "a", Y.max(0).round(2).tolist())
    D = P["CONSOLE_DESSUS"]; v = P["CON_005"]
    dit("volets UP / dessus (u v n)", croise(v[0], v[1], D[0], D[1]), I_PONT)
    t = P["CON_001_TOILE"]; m1, mt = g("CON_001", "rotation"), g("CON_001_TOILE", "rotation")
    for d in (0., 15., 30.9, -8.2, -23.4): e = max(d, mt["positions"]["REV"]); X = croise(bouge(P["CON_001"][0], mvt(m1, d)), P["CON_001"][1], bouge(t[0], mvt(mt, e)), t[1]); dit("manette / toile a %.1f (repere de la toile)" % d, X, np.linalg.inv(m_levier(TH_IDLE - e))); X = croise(bouge(P["CON_001"][0], mvt(m1, d)), P["CON_001"][1], *P["CONSOLE_DOS"][:2]); dit("   manette / dos", X, np.linalg.inv(m_levier(TH_IDLE - d))); X = croise(bouge(t[0], mvt(mt, e)), t[1], *P["CONSOLE_DOS"][:2]); dit("   toile / dos (repere toile)", X, np.linalg.inv(m_levier(TH_IDLE - e)))
    from fixes import M_SOL; S = np.linalg.inv(M_SOL); T_, W_, C_ = P["SOL_001"], P["CONSOLE_PUITS"], P["CONSOLE_CAISSE"]
    dit("trappe / puits", croise(*T_[:2], *W_[:2]), S); dit("trappe / sangle", croise(*T_[:2], *P["SOL_002"][:2]), S); dit("trappe levee de 14 / caisse", croise(bouge(T_[0], mvt(g("SOL_001", "translation"), 14.)), T_[1], *C_[:2]), S); dit("tirette / pompe", croise(*P["SOL_003"][:2], *P["CONSOLE_POMPE"][:2]), S); dit("levier / puits", croise(*P["SOL_004"][:2], *W_[:2]), S); dit("levier / pompe", croise(*P["SOL_004"][:2], *P["CONSOLE_POMPE"][:2]), S)
    for a in (0, 20, 30, 40, 45, 50, 55, 60, 65, 70, 75): V = bouge(P["SOL_004"][0], mvt(g("SOL_004", "rotation"), a)); X = croise(V, P["SOL_004"][1], *C_[:2]); Y = croise(V, P["SOL_004"][1], *W_[:2]); q = app(S, V / MM); print("levier a", a, "caisse", len(X), "puits", len(Y), "bout", q[q[:, 1].argmin()].round(1), "plus haut", q[:, 2].max().round(1))
