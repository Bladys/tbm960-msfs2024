# fabrique pieces6_prise.py version 6 a partir de la version 5
S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; s=open(S+"porte6/src/pieces6_prise_v5.py",encoding="utf-8").read()
def entre(a,b):
    i=s.index(a); return s[i:s.index(b,i)]
tete='''# -*- coding: utf-8 -*-
"""Prise de main du montant oblique de la porte pilote, VERSION 6 (26/12, 23 h), apres la photo 07 du retour sur la copie 6 : de l'oeil du pilote on LIT la joue moulee et la fente. Versions d'avant : pieces6_prise_v1.py a _v5.py.
Changement de principe : plus aucun bossage au-dela de la glace. L'arete du montant, cote cabine, recule un peu de la vitre au droit de la prise (recul(x), RECUL mm au plus) ; l'ebrasement devient la une JOUE en pan coupe, tournee vers la glace ET vers le pilote ; le creux s'ouvre dans cette joue, toujours du cote de la vitre. Le bord de la glace, lui, file droit : silhouette tendue.
  contour()         -> Courbe : ouverture de la glace dans la garniture (vitre_porte + recul). pieces6_porte.vitre_poignee() la rend.
  ebrasement()      -> Maille : remplace K.ebrasement("vitre_porte6", 12, bord_mm=9, rangs=11, pas_mm=24) sur tout le tour de la glace. Hors de la prise, c'est lui, point pour point ; memes stations que le panneau, donc bord a bord.
  etiquette_prise() -> dict de DECORS (pose_decor), image pp_etiquette_prise : « HANDLE HERE », a plat sur la face CABINE du montant, au-dessus de la joue, pointe vers elle.      dessine(dossier) ecrit l'image (Pillow, hors de Blender).
  decolle(etiquette, garniture) : ecarte l'etiquette de 0,32 mm au moins de la garniture. APPLIQUE TOUT SEUL : etiquette_prise() branche _branche() sur atlas.pose_decor.
  mesures()         -> chiffres de controle.
Reperes : x = abscisse mm le long de la courbe commune vitre_porte (croit vers le haut et l'arriere du montant) ; v = 0 a l'arete cote cabine, 4 au bord de la glace."""
import math
import numpy as np
import peau as K
from peau import Maille, Courbe, IN

XC = 392.0                                                                            # milieu du creux
RECUL = 20.0                                                                          # mm : recul de l'arete au plus large de la joue
HAUT_, BAS = (102.0, -26.0), (-52.0, -112.0)                                          # x - XC : la joue nait en pointe (haut) et s'elargit jusque-la ; elle finit plus court (bas)
ZONE = (XC - 150.0, XC + 140.0)                                                       # x : hors de ces bornes, ebrasement ordinaire
ARETE = 17.0                                                                          # mm : douceur de l'arete de la joue (bras du conge ; ordinaire : 27) ; petit = arete plus lisible
PLAT = .42                                                                            # bras du cote de la glace (ordinaire : 0,9) ; petit = joue plus plane
VC = 2.02                                                                             # place du creux sur la joue (v)
LONG, LARG, DEPOUILLE, R_BORD, H_CREUX = 104.0, 19.5, 6.0, 2.0, 16.0                  # creux : longueur, largeur, depouille (degres), arrondi du bord, enfoncement suivant l'axe du creux
INCL = 0.0                                                                            # degres : axe du creux, incline vers la cabine depuis la normale de la joue
B0 = -LARG / 2                                                                        # le contour du creux est compte depuis son milieu
ANGLE_R, ANGLE_C, PAS_R = 6.0, 3.0, 3.4                                               # maillage : degres au plus entre deux rangs, entre deux colonnes, et mm au plus entre deux rangs
MAT = "z_sable"
_M = {}


def _s(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * t * (10 - 15 * t + 6 * t * t)
def _u(v): return K._unit(np.asarray(v, float))


def recul(x):
    """recul de l'arete (mm) : pointe longue en haut, bout bas plus court, courbure continue"""
    d = np.asarray(x, float) - XC; t = np.clip((HAUT_[0] - d) / (HAUT_[0] - HAUT_[1]), 0, 1); return RECUL * _s(t ** .85, 0, 1) * (1 - _s(d, BAS[0], BAS[1]))


def contour():
    if "ct" not in _M: c = K.C("vitre_porte"); l = c.l[:len(c.q)]; g = recul(l); q = c.q.copy(); k = np.flatnonzero(g > 0); q[k] += c.normale(l[k], 4.0) * (g[k] / IN)[:, None]; _M["ct"] = Courbe(q, True, "vitre_porte6")
    return _M["ct"]


# ------------------------------------------------------------------ surface
def _ordinaire():
    """la nappe de K.ebrasement sans detente, et ses stations (memes calculs que lui)"""
    if "ord" not in _M:
        import pieces6_porte as M
        c = M.vitre_poignee(); m = K.ebrasement("vitre_porte6", 12.0, bord_mm=9.0, rangs=11, pas_mm=24, tendre=False); l = c.stations(24); x = K.C("vitre_porte").proche(c.a(l))[0]; _M["ord"] = (m, l, x, len(l))
    return _M["ord"]


def _table():
    """grandeurs lisses le long de x, au pas de 1 mm : arete, sa normale dans la carte, bout sur la glace, sens, douceur"""
    if "t" in _M: return _M["t"]
    m, l, x, n = _ordinaire(); c0 = K.C("vitre_porte"); v = K.verre("vitre_porte"); X = np.arange(170, 606.0); G = m.V.reshape(12, n + 1, 3); w = np.exp(-.5 * (np.arange(-12, 13) / 4.) ** 2); w /= w.sum()
    li = lambda A: np.stack([np.convolve(np.r_[2 * a[0] - a[12:0:-1], a, 2 * a[-1] - a[-2:-14:-1]], w, "valid") for a in A.T], 1)          # bruit d'echantillonnage des courbes
    i = np.argsort(x); kv = np.interp(X, x[i], v.proche(K.vers_carte(G[-1, :n][i], "X")[0])[0]); qv = li(v.a(kv)); q0, n0 = li(c0.a(X)), li(c0.normale(X)); qc = q0 + n0 * (recul(X) / IN)[:, None]
    P = K.point(qc); S1, S2, M = K._ev(K._CS, qc, 1, 0), K._ev(K._CS, qc, 0, 1), K.normale(qc); T_ = _u(np.gradient(P, axis=0)); W = np.cross(M, T_); W = _u(W * np.sign((W * (K.exterieur(qv, 12.0) - P)).sum(1))[:, None])          # W : dans S, d'equerre a l'arete, vers la glace
    e = np.maximum(recul(X) / RECUL, 0); T = dict(X=X, qc=qc, P=P, M=M, W=W, P1=K.exterieur(qv, 12.0), X1=-K.normale(qv, K._CX), e=e); _M["t"] = T; return T


def _repere(T): return T["P"], T["W"], T["M"]


def _hermite(T, u):
    """ebrasement ordinaire (le Hermite de K.ebrasement), aux bras raccourcis au droit de la joue"""
    P, W, _ = _repere(T); u = np.asarray(u, float)[:, None]; e = _s(T["e"], 0, .55); d = np.linalg.norm(T["P1"] - P, axis=1); h0 = (np.minimum(9.0 * 3 / IN, 1.6 * d) * (1 - e) + ARETE / IN * e)[:, None]; h1 = (.9 * d * (1 - e) + PLAT * d * e)[:, None]; return (1 + 2 * u) * (1 - u) ** 2 * P + u * (1 - u) ** 2 * h0 * W + u * u * (3 - 2 * u) * T["P1"] + u * u * (u - 1) * h1 * _u(T["X1"])


'''
lit=entre("def _lit(x):","def surface(x, v):").rstrip()+"\n\n\n"
surf='''def surface(x, v):
    """points (n, 3) en pouces H de l'ebrasement avec sa joue, sans le creux"""
    x, v = np.broadcast_arrays(np.asarray(x, float), np.asarray(v, float)); x, v = x.ravel(), v.ravel(); return _hermite(_lit(x), v / 4)


'''
norm=entre("def normale(x, v","# ------------------------------------------------------------------ creux").replace("n = normale([XC], [2.5])[0]","n = normale([XC], [2.0])[0]").replace("np.clip(v - k, 0, 4), np.clip(v + k, 0, 4)","np.clip(v - k, 1e-3, 4), np.clip(v + k, 1e-3, 4)")
rangs='''def _rangs():
    """rangs de la coupe : ANGLE_R degres et PAS_R mm au plus entre deux ; et les deux rangs qui encadrent le creux"""
    if "rg" in _M: return _M["rg"]
    v = np.linspace(0, 4, 1601); S = surface(np.full(1601, XC), v); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))] * IN; t = _u(np.gradient(S, s, axis=0)); w = np.maximum(np.degrees(np.linalg.norm(np.gradient(t, s, axis=0), axis=1)) / ANGLE_R, 1 / PAS_R); q = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(s))]
    x, vc = _pied(_stade(R0 + COLLET, 46)); dv = 1.3 / (s[-1] / 4); K_ = [0, vc.min() - dv, vc.max() + dv, 4]; R = [0.0]
    for a_, b_ in zip(K_[:-1], K_[1:]): qa, qb = np.interp([a_, b_], v, q); n = max(1, int(math.ceil(qb - qa - .05))); R += list(np.interp(np.linspace(qa, qb, n + 1)[1:], q, v))
    R = np.array(R); _M["rg"] = (R, int(np.argmin(abs(R - K_[1]))), int(np.argmin(abs(R - K_[2])))); return _M["rg"]


'''
axes='''# ------------------------------------------------------------------ creux
def _axes():
    """repere du creux : origine en (XC, VC), ea le long du montant, eb vers la glace dans la joue, D enfoncement"""
    if "ax" in _M: return _M["ax"]
    f = lambda x, v: surface([x], [v])[0]; o = f(XC, VC); ea = _u(f(XC + 40, VC) - f(XC - 40, VC)); eb = f(XC, VC + .3) - f(XC, VC - .3); mmv = np.linalg.norm(eb) * IN / .6; eb = _u(eb - (eb @ ea) * ea); nf = _u(np.cross(ea, eb)); T = _lit(np.array([XC])); W, M = T["W"][0], T["M"][0]; nf = nf * np.sign(nf @ W)
    i = math.radians(INCL); D = -(nf * math.cos(i) - eb * math.sin(i)); R = np.stack([ea, eb, D], 1); _M["ax"] = dict(o=o, R=R, Ri=np.linalg.inv(R), nf=nf, mmv=mmv); return _M["ax"]


def _ab(P): A = _axes(); return ((P - A["o"]) @ A["Ri"].T) * IN


def _pied(ab):
    """(x, v) du point de la surface qui se projette en (a, b) suivant l'axe du creux"""
    ab = np.asarray(ab, float); x, v = XC + ab[:, 0], np.clip(VC + ab[:, 1] / _axes()["mmv"], .6, 3.8)
    for _ in range(20):
        r = _ab(surface(x, v))[:, :2] - ab; jx = (_ab(surface(x + .2, v))[:, :2] - _ab(surface(x - .2, v))[:, :2]) / .4; jv = (_ab(surface(x, v + .01))[:, :2] - _ab(surface(x, v - .01))[:, :2]) / .02; d = jx[:, 0] * jv[:, 1] - jx[:, 1] * jv[:, 0]; x = x - np.clip((r[:, 0] * jv[:, 1] - r[:, 1] * jv[:, 0]) / d, -5, 5); v = np.clip(v - np.clip((jx[:, 0] * r[:, 1] - jx[:, 1] * r[:, 0]) / d, -.2, .2), .3, 3.95)
    assert abs(_ab(surface(x, v))[:, :2] - ab).max() < .01, "pied du creux"; return x, v


'''
creux=entre("R0 = LARG / 2 + R_BORD / 2","# ------------------------------------------------------------------ assemblage")
ass=entre("# ------------------------------------------------------------------ assemblage","# ------------------------------------------------------------------ etiquette")
ass=ass.replace("for v in (1.35, 1.75, 2.0, 2.4, 3.0, 3.4)","for v in (.05, .5, 1.0, 1.6, 2.4, 3.2)")
ass=ass.replace("FONDU[0]","ZONE[0]").replace("FONDU[3]","ZONE[1]")
ass=ass.replace('uA = coupe()["uA"]; uv = np.array([v * uA if v <= 1 else np.interp(v, coupe()["v"], coupe()["u"]) for v in V_RANGS])','uv = np.array(V_RANGS) / 4')
fin=s[s.index("# ------------------------------------------------------------------ etiquette"):]
open(S+"retours_copie6/porte/src6/fin_v5.txt","w",encoding="utf-8").write(fin)
fin=fin[:fin.index("def volume(")]
open(S+"retours_copie6/porte/src6/pieces6_prise.py","w",encoding="utf-8").write(tete+lit+surf+norm+rangs+axes+creux+ass+fin)
