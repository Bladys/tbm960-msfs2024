# -*- coding: utf-8 -*-
"""Formes simples du groupe de parc vu de loin : niveaux 3 (moins de 10 % de la hauteur de l'écran, soit 144 pixels sur 1440) et 4 (moins de 3,2 %, soit 46 pixels).

À ces tailles un allègement automatique troue les tôles et casse les tubes ; ici chaque grande pièce est redessinée en quelques faces, à ses vraies cotes (cotes_gb23.py), et reprend la teinte de l'endroit qu'elle remplace.
LOINTAINS[piece](q) rend None (allègement habituel), [] (pièce absente) ou [(contour en pouces, sens direct vu de dehors ; point dont on reprend l'image)] ; toute pièce qui n'est pas nommée ici disparaît à partir du niveau 3."""
import math
import numpy as np
import cotes_gb23 as G

IN = 25.4; V = lambda *q: np.array(q, float)


def f(P, vers, cible=None):
    """une face plane (points en mm), tournée vers « vers » ; le premier point doit voir tous les autres"""
    P = np.asarray(P, float); n = sum(np.cross(P[k] - P[0], P[k + 1] - P[0]) for k in range(1, len(P) - 1)); P = P if n @ np.asarray(vers, float) > 0 else P[::-1]
    return P / IN, np.asarray(P.mean(0) if cible is None else cible, float) / IN


def boite(x, h, a, sans="", cible=None):
    """boîte droite ; sans : faces absentes parmi g d (côtés), h b (dessus, dessous), v r (avant, arrière)"""
    (x0, x1), (h0, h1), (a0, a1) = x, h, a; Q = lambda X, H, A: [V(X[i], H[i], A[i]) for i in range(4)]
    L = dict(g=(Q((x1,) * 4, (h0, h1, h1, h0), (a0, a0, a1, a1)), (1, 0, 0)), d=(Q((x0,) * 4, (h0, h1, h1, h0), (a0, a0, a1, a1)), (-1, 0, 0)), h=(Q((x0, x1, x1, x0), (h1,) * 4, (a0, a0, a1, a1)), (0, 1, 0)), b=(Q((x0, x1, x1, x0), (h0,) * 4, (a0, a0, a1, a1)), (0, -1, 0)),
             v=(Q((x0, x1, x1, x0), (h0, h0, h1, h1), (a1,) * 4), (0, 0, 1)), r=(Q((x0, x1, x1, x0), (h0, h0, h1, h1), (a0,) * 4), (0, 0, -1)))
    return [f(P, n, cible) for k, (P, n) in L.items() if k not in sans]


def tronc(b, h, B, H, sans=""):
    """boîte dont le dessus n'a pas la taille du dessous : b, B = (x0, x1, a0, a1) aux hauteurs h et H"""
    q = lambda c, y: [V(c[0], y, c[2]), V(c[1], y, c[2]), V(c[1], y, c[3]), V(c[0], y, c[3])]; P, R = q(b, h), q(B, H); L = [f([P[i], P[(i + 1) % 4], R[(i + 1) % 4], R[i]], n) for i, n in enumerate(((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0)))]
    return L + [f(R, (0, 1, 0))] + ([] if "b" in sans else [f(P, (0, -1, 0))])


def prisme(C, v0, v1, axe, bouts=(1, 1), sans=()):
    """contour C (convexe ou étoilé depuis son premier point) étiré de v0 à v1 ; axe "x" : C = (a, h) ; axe "a" : C = (x, h) ; sans : côtés absents"""
    p = (lambda q, v: V(v, q[1], q[0])) if axe == "x" else (lambda q, v: V(q[0], q[1], v)); e = V(1, 0, 0) if axe == "x" else V(0, 0, 1); C = [np.asarray(q, float) for q in C]; s = sum(C[i][0] * C[(i + 1) % len(C)][1] - C[(i + 1) % len(C)][0] * C[i][1] for i in range(len(C))); L = []
    for i in range(len(C)):
        if i in sans: continue
        a, b = C[i], C[(i + 1) % len(C)]; n = (b[1] - a[1], a[0] - b[0]) if s > 0 else (a[1] - b[1], b[0] - a[0]); L.append(f([p(a, v0), p(b, v0), p(b, v1), p(a, v1)], p(n, 0) - p((0, 0), 0)))
    if bouts[0]: L.append(f([p(q, v0) for q in C], -e))
    if bouts[1]: L.append(f([p(q, v1) for q in C], e))
    return L


def cylindre(c, r, v0, v1, n, axe="a", bouts=(1, 1)):
    """c : centre dans le plan perpendiculaire à l'axe ((x, h) pour a, (a, h) pour x, (x, a) pour h) ; r : rayon, ou deux rayons"""
    r = (r, r) if np.isscalar(r) else r; k = 1 / math.cos(math.pi / n) ** .5; t = [2 * math.pi * (i + .5) / n for i in range(n)]; C = [(c[0] + k * r[0] * math.cos(q), c[1] + k * r[1] * math.sin(q)) for q in t]
    if axe != "h": return prisme(C, v0, v1, axe, bouts)
    p = lambda q, v: V(q[0], v, q[1]); L = [f([p(C[i], v0), p(C[(i + 1) % n], v0), p(C[(i + 1) % n], v1), p(C[i], v1)], p((math.cos(2 * math.pi * (i + 1) / n), math.sin(2 * math.pi * (i + 1) / n)), 0)) for i in range(n)]
    return L + ([f([p(q, v0) for q in C], (0, -1, 0))] if bouts[0] else []) + ([f([p(q, v1) for q in C], (0, 1, 0))] if bouts[1] else [])


def tube(P, r, n=4, bouts=False):
    """tube à n côtés le long d'une ligne brisée"""
    P = np.asarray(P, float); T = np.diff(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T[0], (0, 1, 0)); u = u if np.linalg.norm(u) > .1 else np.cross(T[0], (1, 0, 0)); u /= np.linalg.norm(u); k = r / math.cos(math.pi / n) ** .5; R = []
    for i in range(len(P)):
        t = T[0] if i == 0 else T[-1] if i == len(T) else T[i - 1] + T[i]; t = t / np.linalg.norm(t); u = u - (u @ t) * t; u /= np.linalg.norm(u); w = np.cross(t, u); e = 1.0 if i in (0, len(T)) else 1 / max(.5, float(T[i - 1] @ t)); d = (T[i] - T[i - 1]) if 0 < i < len(T) else None; q = []
        for j in range(n):
            g = 2 * math.pi * (j + .5) / n; v = k * (math.cos(g) * u + math.sin(g) * w)
            if d is not None and np.linalg.norm(d) > 1e-6: d_ = d / np.linalg.norm(d); v = v + (e - 1) * (v @ d_) * d_      # coude : l'onglet s'allonge dans le plan du coude
            q.append(P[i] + v)
        R.append(q)
    L = [f([R[i][j], R[i][(j + 1) % n], R[i + 1][(j + 1) % n], R[i + 1][j]], (R[i][j] + R[i][(j + 1) % n]) / 2 - P[i]) for i in range(len(P) - 1) for j in range(n)]
    return L + ([f(R[0], -T[0]), f(R[-1], T[-1])] if bouts else [])


def plaque(C, v, axe="x", ep=0.0):
    """plaque mince vue des deux côtés : C = (a, h) à l'abscisse v pour x ; faces écartées de ep"""
    p = (lambda q, d: V(v + d, q[1], q[0])) if axe == "x" else (lambda q, d: V(q[0], q[1], v + d)); e = V(1, 0, 0) if axe == "x" else V(0, 0, 1); return [f([p(q, ep / 2 + .4) for q in C], e), f([p(q, -ep / 2 - .4) for q in C], -e)]


def reduit(P, pas):
    """ligne brisée ramenée à un point tous les « pas » millimètres environ, bouts gardés"""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, s[-1], max(2, int(round(s[-1] / pas)) + 1)); return np.stack([np.interp(q, s, P[:, k]) for k in range(3)], 1)


MIR = np.array([-1.0, 1, 1])
def deux(L): return L + [(P[::-1] * MIR, c * MIR) for P, c in L]                  # la même chose à droite


# ------------------------------------------------------------------ carrosserie
def grand_bac():
    B = G.BAC; X, Xf = B["demi"], B["demi_fond"]; a0, a1 = B["a"]; hf, hp, H, Hr, ap = B["h_fond"], B["h_pli"], B["h_haut"], B["h_haut_ar"], B["a_pente"]; L = []
    for d, s in ((0.0, 1), (3.0, -1)):                                            # dehors, puis dedans : même bord supérieur, le reste rentré de 3 mm
        x, xf, r, v, f_, p = X - d, Xf - d, a0 + d, a1 - d, hf + 2 * d, hp + d * .4; b0, b1 = a0 if d == 0 else a0 + .4, a1 if d == 0 else a1 - .4; xb = X if d == 0 else X - .4
        for c in (1, -1):
            L.append(f([V(c * x, p, r), V(c * xb, Hr, b0), V(c * xb, H, ap), V(c * xb, H, b1), V(c * x, p, v)], (c * s, 0, 0), (c * X, 660, -430) if s > 0 else (c * (X - 2), 700, -430)))
            L.append(f([V(c * x, p, r), V(c * x, p, v), V(c * xf, f_, v), V(c * xf, f_, r)], (c * s, -s, 0)))
        L.append(f([V(-xf, f_, r), V(xf, f_, r), V(x, p, r), V(xb, Hr, b0), V(-xb, Hr, b0), V(-x, p, r)], (0, 0, -s))); L.append(f([V(-xf, f_, v), V(xf, f_, v), V(x, p, v), V(xb, H, b1), V(-xb, H, b1), V(-x, p, v)], (0, 0, s)))
        if s > 0: L.append(f([V(-xf, f_, r), V(xf, f_, r), V(xf, f_, v), V(-xf, f_, v)], (0, -1, 0)))
    return L


def bac_gauche():
    B = G.BAC_G; xi, xe = 182.0, 297.0; r, v = -280.0, 64.0; hi, he, br, bv = B["h_int"], B["h_ext"], B["h_fond_ar"], B["h_fond_av"]; c0, c1 = B["a_cassure"]; L = []
    for x, h, s in ((xe, he, 1), (xi, hi, -1)): L.append(f([V(x, h, v), V(x, h, r), V(x, br, r), V(x, br, c0), V(x, bv, c1), V(x, bv, v)], (s, 0, 0), (x, 400, -80) if s > 0 else None))
    L += [f([V(xi, bv, v), V(xe, bv, v), V(xe, he, v), V(xi, hi, v)], (0, 0, 1)), f([V(xi, br, r), V(xe, br, r), V(xe, he, r), V(xi, hi, r)], (0, 0, -1))]
    for a0, h0, a1, h1 in ((r, br, c0, br), (c0, br, c1, bv), (c1, bv, v, bv)): L.append(f([V(xi, h0, a0), V(xe, h0, a0), V(xe, h1, a1), V(xi, h1, a1)], (0, -1, 0)))
    b = 430.0; d = 3.0                                                          # dedans : parois et fond, sur la hauteur que l'on voit
    L += [f([V(xe - .4, he, r), V(xe - .4, he, v), V(xe - d, b, v - d), V(xe - d, b, r + d)], (-1, 0, 0)), f([V(xi + .4, hi, r), V(xi + .4, hi, v), V(xi + d, b, v - d), V(xi + d, b, r + d)], (1, 0, 0)), f([V(xi, hi, v - .4), V(xe, he, v - .4), V(xe - d, b, v - d), V(xi + d, b, v - d)], (0, 0, -1)), f([V(xi, hi, r + .4), V(xe, he, r + .4), V(xe - d, b, r + d), V(xi + d, b, r + d)], (0, 0, 1)), f([V(xi + d, b, r + d), V(xe - d, b, r + d), V(xe - d, b, v - d), V(xi + d, b, v - d)], (0, 1, 0))]
    return L


def persiennes():
    a0, a1 = G.PERSIENNES["a"]; h0, h1 = G.PERSIENNES["h"]; n = G.PERSIENNES["fentes"]; e = 17.0; l = (a1 - a0 - e) / 2; pas = (h1 - h0 - 12.4) / (n - 1)
    return [f([V(298.2, h, a), V(298.2, h, a + l), V(298.2, h + 9, a + l), V(298.2, h + 9, a)], (1, 0, 0), (284.5, 520, -85)) for c in range(2) for i in range(n) for a, h in [(a0 + c * (l + e), h0 + i * pas)]]


_C = {k: V(*v) for k, v in G.C_CAPOT.items()}
for _k in "ACE": _C[_k][2] = 101.0


def capot(dedans=False):
    d = 3.0 if dedans else 0.0; s = -1 if dedans else 1; P = {k: v - V(d if v[0] > 0 else 0, d if v[1] > 300 else 0, d if v[2] > 200 else 0) for k, v in _C.items()}; L = []
    demi = [([P[k] for k in "ACDB"], (1, 1, 0)), ([P[k] for k in "CEFGHD"], (1, 0, 0)), ([P[k] for k in "BDHI"], (1, .6, 1))]; m = lambda q: q * MIR
    for Q, n in demi: L += [f(Q, V(*n) * s), f([m(q) for q in Q], V(-n[0], n[1], n[2]) * s)]
    return L + [f([P["A"], P["B"], m(P["B"]), m(P["A"])], (0, s, 0), (100, 597, 200) if not dedans else None), f([P["B"], P["I"], m(P["I"]), m(P["B"])], (0, s, s), (50, 400, 470) if not dedans else None)]


def ouverture():
    """trou de l'anneau de levage et du bouchon : sombre, posé sur le dessus et sur le haut du nez"""
    x = 57.0; B, I = _C["B"], _C["I"]; t = (597 - 555) / (597 - 275); n = V(0, .427, .904); q = V(0, 597, 386) + t * (V(0, 275, 538) - V(0, 597, 386)); c = (0, 570, 398)
    return [f([V(-x, 598.4, 256), V(x, 598.4, 256), V(x, 598.4, 386.6), V(-x, 598.4, 386.6)], (0, 1, 0), (0, 597, 250)), f([V(-x, 598.4, 386.6), V(x, 598.4, 386.6), q + n * 1.4 + V(x, 0, 0), q + n * 1.4 - V(x, 0, 0)], (0, .4, .9), c)]


# ------------------------------------------------------------------ pupitre
X0, HB = G.FACE_BAS[0], G.PUPITRE["h_bas"]; A0, A1 = -240.0, 70.0
def caisson(): return prisme([(-262, HB + 1), (100, HB + 1), (100, 647), (-86, 647), (-262, 512)], -238, 63, "a")
def dessus(): return boite((-84, 100), (646, 664), (A0, A1), sans="b")
def cadre_noir(): return prisme([(X0, 512), (X0, HB), (-262, HB), (-262, 500), (-88, 634), (-88, 663)], A0, A1, "a", sans=(3,))
def bouton(B, r=15.0):
    q = lambda u, v: np.asarray(G.face(B["u"] + u, B["v"] + v, 13.0)) * IN; c = np.asarray(G.face(B["u"], B["v"], 15.0)) * IN; return [f([q(r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 7)[:-1]], G.N_FACE, c)]
def champignon(n): return cylindre((G.ARRET["x"], G.ARRET["a"]), 30.0, 664, 697, n, "h", (0, 1))


def barres():
    """barres de protection du couvercle : c'est leur ligne qui dépasse du pupitre"""
    return [z for v, d in ((115.0, 46.0), (242.5, 46.0)) for z in tube([np.asarray(G.face(u, v, d)) * IN for u in (0.0, 291.0)], 4.0, 3)]


# ------------------------------------------------------------------ châssis
def cadre(n, fin):
    XL = G.LONGERON["x"]; g = [(62, 255, 515), (XL - 18, 255, 424), (XL, 250, 412), (XL, 147, 381.6), (XL, 147, -222), (XL, 121, -292), (XL, 121, -560), (XL - 18, 121, -600), (XL - 60, 121, -617)] if fin else [(62, 255, 515), (XL, 252, 414), (XL, 147, 381.6), (XL, 147, -222), (XL, 121, -292), (XL, 121, -575), (XL - 42, 121, -617)]
    return tube(g + [(-x, h, a) for x, h, a in g[::-1]], G.TUBE / 2, n)
def arceau(a, r, h, n): g = [(213, 147, a), (203, 186, a), (203, h - 82, a), (122, h, a)]; return tube(g + [(-x, q, a) for x, q, a in g[::-1]], r, n)
def supports(n): return deux(tube([(G.SUPPORT_BAC["x"], G.SUPPORT_BAC["h"], -629.5), (G.SUPPORT_BAC["x"], G.SUPPORT_BAC["h"], -330), (G.SUPPORT_BAC["x"], 422, -299), (G.SUPPORT_BAC["x"], 137, -299)], G.TUBE / 2, n))
def protege_roues(): return deux([z for (x0, a0), (x1, a1) in (((219, 74), (293, -104)), ((293, -104), (221, -104))) for z in [f([V(x0, 133, a0), V(x1, 133, a1), V(x1, 161, a1), V(x0, 161, a0)], s * V(a0 - a1, 0, x1 - x0)) for s in (1, -1)]])


def timon():
    (r0, v0, x0), (r1, v1, x1), (h0, h1) = G.TIMON["bas"], G.TIMON["haut"], G.TIMON["h"]; p = lambda c, b, v: V(c * (x1 if b else x0), h1 if b else h0, (v1 if b else v0) if v else (r1 if b else r0)); L = []
    for c in (1, -1): L.append(f([p(c, 0, 0), p(c, 0, 1), p(c, 1, 1), p(c, 1, 0)], (c, 0, 0)))
    return L + [f([p(1, 0, v), p(-1, 0, v), p(-1, 1, v), p(1, 1, v)], (0, 0, 1 if v else -1)) for v in (0, 1)] + [f([p(1, 1, 0), p(-1, 1, 0), p(-1, 1, 1), p(1, 1, 1)], (0, 1, 0))]


def trous_timon():
    """trous de la face avant, sombres"""
    (_, v0, _), (_, v1, _), (h0, h1) = G.TIMON["bas"], G.TIMON["haut"], G.TIMON["h"]; u = V(0, h1 - h0, v1 - v0); u /= np.linalg.norm(u); n = V(0, -u[2], u[1]); L = []
    for h, r in G.TIMON["trous"][1:]: c = V(0, h, v0 + (v1 - v0) * (h - h0) / (h1 - h0)) + n * 1.2; L.append(f([c + r * (math.cos(t) * V(1, 0, 0) + math.sin(t) * u) for t in np.linspace(0, 2 * math.pi, 7)[:-1] + .52], n, c - n * 30))
    return L


def fourche():
    C = [(532, 318), (600, 318), (603, 212), (547, 82), (515, 82), (512, 150), (531, 240)]; return [z for x in (-55.0, 55.0) for z in plaque(C, x, "x", 5.0)] + plaque([(-57, 202), (57, 202), (57, 318), (-57, 318)], 601.0, "a", 3.0)
def chape(): C = [(455, 262), (455, 160), (478, 116), (500, 116), (531, 190), (531, 300)]; return [z for x in (-60.5, 60.5) for z in plaque(C, x, "x", 4.0)] + plaque([(-60, 228), (60, 228), (60, 275), (-60, 275)], 455.0, "a", 3.0)
def disque_jante(s, ar=True):
    """la roue entre les flancs du pneu : un disque de chaque côté, au ras du flanc, mêmes seize côtés que le bandage de famille.py : pas de jour entre les deux"""
    x, a, h, r, z = (s * G.ROUE_AR["x"], G.ROUE_AR["a"], G.H_AR, 125.0, 31.0) if ar else (0.0, G.ROUE_AV["a"], G.H_AV, 80.0, 33.0); n = 16; t = np.linspace(0, 2 * math.pi, n, endpoint=False) + math.pi / n; k = r / math.cos(math.pi / n) ** .5
    return [f([V(x + c * z, h + k * math.sin(q), a + k * math.cos(q)) for q in t], (c, 0, 0), (x + c * z, h + .55 * r, a)) for c in (1, -1)]


# ------------------------------------------------------------------ câble lové
def rouleau():
    """le vrai chemin du câble au fond du bac (mouv_gb23_cable.ROULEAU), en tube à trois côtés"""
    import mouv_gb23_cable as C
    return [z for k, pas in (("rouleau_a", 165.0), ("rouleau_u", 85.0), ("rouleau_x", 120.0)) for z in tube(reduit(np.asarray(C.ROULEAU[k]) * IN, pas), 14.0, 3)]


def anneau(h=556.0, r0=(238.0, 171.0), r1=(172.0, 112.0), n=8):
    """le même, vu de très loin : un anneau plat"""
    t = [2 * math.pi * (i + .5) / n for i in range(n + 1)]; p = lambda r, q: V(r[0] * math.cos(q), h, -456 + r[1] * math.sin(q)); return [f([p(r0, t[i]), p(r0, t[i + 1]), p(r1, t[i + 1]), p(r1, t[i])], (0, 1, 0)) for i in range(n)]


# ------------------------------------------------------------------ tableau : pièce -> (niveau 3, niveau 4)
N = lambda: []; _t = lambda f3, f4: (f3, f4); DEUX = lambda fct: (fct, fct)
TABLE = {
    "CAR_BAC": DEUX(grand_bac), "CAR_BAC_TAPIS": DEUX(lambda: [f([V(-205, 483, -625), V(205, 483, -625), V(205, 483, -290), V(-205, 483, -290)], (0, 1, 0))]), "CAR_BAC_G": DEUX(bac_gauche), "CAR_BAC_G_FOND_NOIR": (persiennes, N),
    "CAR_CAPOT": DEUX(capot), "CAR_CAPOT_MOUSSE": (lambda: capot(True), N), "CAR_CAPOT_GARNITURE": DEUX(ouverture),
    "PUP_CAISSON": DEUX(caisson), "PUP_DESSUS": DEUX(dessus), "PUP_ENCADREMENT": DEUX(cadre_noir), "PUP_BOUTON_DC": (lambda: bouton(G.BOUTON_DC), N), "PUP_BOUTON_AC": (lambda: bouton(G.BOUTON_AC), N), "PUP_BARRES": (barres, N), "PUP_ARRET_TETE": (lambda: champignon(8), lambda: champignon(5)),
    "CHA_CADRE": (lambda: cadre(4, True), lambda: cadre(3, False)), "CHA_ARCEAU_AV": (lambda: arceau(81, 15, 582, 4), lambda: arceau(81, 15, 582, 3)), "CHA_ARCEAU_AR": (lambda: arceau(-262, 14, 579, 4), lambda: arceau(-262, 14, 579, 3)), "CHA_SUPPORTS_BAC": (lambda: supports(4), lambda: supports(3)),
    "CHA_EQUERRES": (protege_roues, N), "CHA_TRAVERSES": (lambda: [z for a in (105.0, 220.0, 340.0) for z in boite((-199, 199), (118, 124), (a - 20, a + 20), sans="gdvr")], N), "CHA_PLATEAU": DEUX(lambda: boite((-204, 204), (127, 133), (-608, -288))), "CHA_ESSIEU": (lambda: boite((-240, 240), (134, 162), (-277, -249), sans="gd"), N),
    "CHA_BATTERIE": DEUX(lambda: boite((-178, 178), (133, 366), (-554, -385), sans="hb")), "CHA_BATTERIE_COUVERCLE": DEUX(lambda: boite((-185, 185), (366, 413), (-561, -378), sans="b")), "CHA_BATTERIE_SANGLE": (lambda: [z for s in (1, -1) for z in [f([V(s * 187, 139, -482), V(s * 187, 139, -466), V(s * 187, 415, -466), V(s * 187, 415, -482)], (s, 0, 0))]], N),
    "CHA_GOUSSET": (lambda: plaque([(4.6, 351), (70, 404), (70, 430), (4.6, 430)], -202.0, "x", 3.0), N), "CHA_BUTEE_BATTERIE": (lambda: plaque([(-203, 133), (203, 133), (203, 186), (-203, 186)], -561.0, "a", 3.0), N), "CHA_TIMON": DEUX(timon), "CHA_TIMON_FOND": (trous_timon, N), "CHA_TIMON_POIGNEE": (lambda: tube([(0, 700, 398), (0, 703, 442), (0, 793, 412), (0, 812, 366)], 9.0, 4), lambda: tube([(0, 700, 398), (0, 703, 442), (0, 793, 412), (0, 812, 366)], 9.0, 3)), "CHA_FOURCHE": DEUX(fourche), "CHA_CHAPE": DEUX(chape),
    "ROUE_AR_G_JANTE": (lambda: disque_jante(1), N), "ROUE_AR_D_JANTE": (lambda: disque_jante(-1), N), "ROUE_AV_JANTE": (lambda: disque_jante(0, False), N),
    "MOT_ALTERNATEUR": (lambda: cylindre((0, 269.5), 104.0, -103, 34, 8, "a", (0, 0)), lambda: cylindre((0, 269.5), 104.0, -103, 119, 6, "a", (0, 0))), "MOT_CLOCHE": (lambda: cylindre((0, 269.5), 103.0, 34, 119, 8, "a", (0, 0)), N), "MOT_BOITIER_AR": DEUX(lambda: boite((-114, 98), (142, 387), (-170, -103))), "MOT_REDRESSEUR": (lambda: boite((-58, 92), (289, 345), (-242, -170), sans="v"), N),
    "MOT_PLATINE": DEUX(lambda: boite((-168, 168), (124, 130), (75, 422))), "MOT_CARTER": (lambda: boite((-120, 120), (138, 421), (119, 330)), lambda: boite((-150, 160), (138, 400), (119, 290), sans="b")), "MOT_CYLINDRE": (lambda: boite((-70, 66), (378, 536), (153, 272), sans="b"), N), "MOT_CULBUTEURS": (lambda: boite((-80, 20), (536, 577), (155, 270), sans="b"), N), "MOT_VOLUTE": (lambda: cylindre((-3, 263), 124.0, 286, 339, 8, "a"), N), "MOT_LANCEUR": (lambda: cylindre((-3, 269), 108.0, 339, 405, 8, "a", (0, 1)), N),
    "MOT_RESERVOIR": (lambda: tronc((-168, 172, 297, 388), 420, (-156, 160, 297, 384), 496) + tronc((-156, 160, 297, 384), 496, (-112, 116, 297, 372), 556), lambda: tronc((-172, 176, 140, 388), 400, (-112, 116, 140, 372), 556)), "MOT_FILTRE_GAZOLE": (lambda: boite((-186, -120), (200, 420), (135, 320), sans="b"), N), "MOT_POT": (lambda: tronc((110, 186, 125, 285), 200, (74, 190, 125, 285), 385) + tronc((74, 190, 125, 285), 385, (74, 146, 125, 285), 552), N), "MOT_FILTRE_AIR": (lambda: cylindre((-131, 476), (52.0, 86.0), 122, 285, 8, "a"), N),
    "CAB_ROULEAU_FOND": (rouleau, anneau), "CAB_ALT_FICHE": DEUX(lambda: boite((229, 279), (540, 656), (-41, 49), sans="b")), "CAB_LOGE_ETUI": DEUX(lambda: boite((102, 198), (480, 700), (-684, -631), sans="v")),
    "CAB_FICHE_CORPS": DEUX(lambda: boite((110, 190), (506, 729), (-690 + 4, -640))), "CAB_FICHE_MANCHON": DEUX(lambda: tube([(150, 508, -660), (150, 416, -660)], 21.0, 4)),
}
ALLEGES = ("CAB_CABLE_28V", "CAB_ROULEAU_HAUT", "CAB_ALT_CABLE", "PUP_COUVERCLE", "PUP_GLACES", "PUP_VOYANT_", "ETIQUETTE_", "ROUE_AR_G_PNEU", "ROUE_AR_D_PNEU", "ROUE_AV_PNEU")      # allégés ou traités ailleurs


class Formes(dict):
    """formes par nom de pièce ; une pièce inconnue disparaît à partir du niveau 3"""
    def get(self, nom, defaut=None):
        if nom in self: return self[nom]
        if nom.startswith(ALLEGES): return None
        t = TABLE.get(nom); return lambda q: None if q < 3 else (t[min(q, 4) - 3]() if t else [])


def dans_le_capot(P, jeu=6.0):
    """distance (mm) dont un point sort du volume du capot fermé, moins le jeu voulu : négatif = dedans"""
    A, B, C, D, F_, G_, H, I = (_C[k] for k in "ABCDFGHI"); q = np.abs(np.asarray(P, float)[:, 0]); X = np.stack([q, *np.asarray(P, float).T[1:]], 1); r = np.full(len(X), -1e9)
    for a, b, c in ((A, C, D), (B, D, H), (A, B, B * MIR), (B, I, I * MIR)): n = np.cross(b - a, c - a); n = n / np.linalg.norm(n); n = n if n @ (a - V(0, 300, 200)) > 0 else -n; r = np.maximum(r, (X - a) @ n)
    return np.maximum(r, q - 218.0) + jeu


if __name__ == "__main__":
    for n, t in TABLE.items():
        if n.startswith("MOT_"):
            for q in (0, 1):
                if not t[q](): continue
                X = np.concatenate([P for P, _ in t[q]()]) * IN; X = X[X[:, 2] > 96]; e = dans_le_capot(X).max() if len(X) else -99
                if e > 0: print("  %s, niveau %d : sort du capot (jeu de 6 mm) de %.0f mm" % (n, q + 3, e))
    for q in (3, 4):
        s = 0
        for n, t in TABLE.items():
            L = t[q - 3](); k = sum(len(P) - 2 for P, _ in L); s += k
            for P, c in L: assert np.isfinite(P).all() and len(P) >= 3, n
            print("  niveau %d %-24s %4d triangles" % (q, n, k)) if k else None
        print("niveau", q, ":", s, "triangles")
