# -*- coding: utf-8 -*-
"""etiquettes.py : toutes les inscriptions de la console, mesurees sur les photos calees (B, D, E, G, J, V) et sur les figures 7.3.9 et 7.8.3 du manuel.
Ecrit brouillon/etiquettes.json : appels a rejouer dans le lot de gravures du socle (construit.py). Longueurs en mm."""
import json, os, math, numpy as np
from PIL import ImageFont
from cotes import *
from forme import coins, rect
import mobiles as MO
F_ = {s: ImageFont.truetype("C:/Windows/Fonts/" + f, 1000) for s, f in (("normal", "ARIALN.TTF"), ("gras", "ARIALNB.TTF"))}; CAP = .716; L = []
def av(c, h, s="normal"): return F_[s].getlength(c) / 1000 * h / CAP
def plan(M): return np.asarray(M, float).tolist()
def met(f, pl, *a, **k): L.append(dict(f=f, pl=plan(pl), a=list(a), k=k))
def stade(l, e, n=8): t = np.linspace(-np.pi / 2, np.pi / 2, n + 1); d = l / 2 - e / 2; r = e / 2; return [(d + r * math.cos(x), r * math.sin(x)) for x in t] + [(-d - r * math.cos(x), -r * math.sin(x)) for x in t]
def arrondi(P, r, n=5): return [tuple(map(float, p)) for p in coins(P, r, n)]


# ------------------------------------------------------------------ dessus
DP = M_PONT
def texte(pl, u, v, t, h, larg=None, **k):
    """larg : largeur d'encre voulue ; sinon la largeur naturelle"""
    s = k.setdefault("style", "gras")                    # traits releves sur B : 0,60 mm pour 4,1 mm de haut, 0,57 pour 3,1
    if larg: k["etroit"] = round(larg / (sum(av(c, h, s) for c in t) - .08 * h), 3)
    met("texte", pl, u, v, t, h, **k)
texte(DP, -72.0, 63.2, "NOSE", 3.2, 11.4); texte(DP, -72.1, 58.4, "DOWN", 3.2, 12.8); met("dessin", DP, -72.0, 49.9, [dict(poly=arrondi([(-2.75, -2.9), (2.75, -2.9), (0, 3.2)], .45))])
met("dessin", DP, -71.75, 11.6, [dict(poly=arrondi([(2.8, 2.9), (-2.8, 2.9), (0, -3.2)], .45))]); texte(DP, -71.5, 3.2, "NOSE", 3.2, 11.3); texte(DP, -71.5, -1.7, "UP", 3.2, 5.6)
texte(DP, -58.1, -37.6, "AILERON TRIM", 4.1, 31.2); texte(DP, -69.0, -43.7, "L", 3.1); texte(DP, -46.8, -43.7, "R", 3.1)
u0, u1, v0, v1, r, ep = -77.5, -38.2, -67.1, -43.8, 5.0, .95
def qrt(cx, cy, a0, a1, n=7): return [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in np.radians(np.linspace(a0, a1, n))]
cad = [(-72.2, v1)] + qrt(u0 + r, v1 - r, 90, 180) + qrt(u0 + r, v0 + r, 180, 270) + qrt(u1 - r, v0 + r, 270, 360) + qrt(u1 - r, v1 - r, 0, 90) + [(-43.7, v1)]; met("trait", DP, cad, ep); met("trait", DP, [(-66.2, v1), (-49.7, v1)], ep)
for t, u, v, l, b in (("UP", 56.25, -1.55, 5.4, -6.25), ("TO", 56.3, -19.4, 5.5, -24.2), ("LDG", 58.0, -37.5, 8.3, -42.4)): texte(DP, u, v, t, 3.1, l); met("dessin", DP, 58.35, b, [dict(poly=stade(10.1, 1.0))])
texte(DP, 67.4, -52.5, "FLAPS", 4.1, 13.7)
# ------------------------------------------------------------------ dos : un repere tangent par texte (x a droite, angle depuis la verticale)
def tang(th, dr=0.):
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th)); o = PIV + np.array([0, c, -s]) * (RA + dr) / MM; return cadre(o, EU, (0, s, c), (0, c, -s))
for th in (-19.25, -12.45, 11.41, 14.68, 38.67):
    for sg in (-1, 1): met("dessin", tang(th), sg * 23.6, 0, [dict(poly=stade(8.2, 1.3))])
for t, th, h, l, g, d in (("MAX", -15.75, 3.6, 7.1, -23.2, 23.45), ("IDLE", 13.05, 3.2, 7.1, -23.2, 23.35), ("REV", 36.94, 3.2, 6.05, -22.9, 22.7)):
    for u in (g, d): texte(tang(th), u, 0, t, h, l)
# ------------------------------------------------------------------ GND FEATHER, pan avant
texte(M_AVANT, -38.2, 40.5, "GND FEATHER", 4.1, 30.9)
for sg in (-1, 1): q = [(-13.75, 35.3), (-13.75, 10.4)] + [(-13.75 + 2.7 * (1 - math.cos(t)), 10.4 - 2.7 * math.sin(t)) for t in np.linspace(.2, np.pi / 2, 6)] + [(-8.6, 7.7)]; met("trait", M_AVANT, [(-38.1 + sg * x, y) for x, y in q], .95)
# ------------------------------------------------------------------ bague du selecteur (face arriere)
FA = M_FACE
def arc_l(t, r, ac, h, dedans=False, etroit=1., esp=0., **k):
    """lettres posees une a une le long d'un arc ; dedans : haut des lettres vers le centre (lecture de gauche a droite en bas)"""
    w = [av(c, h, k.get("style", "normal")) * etroit + esp for c in t]; x = np.cumsum([0] + w)[:-1] + np.array(w) / 2 - sum(w) / 2
    for c, q in zip(t, x):
        if c == " ": continue
        a = ac + (-1 if dedans else 1) * math.degrees(q / r); s = math.radians(a); met("texte", FA, r * math.sin(s), r * math.cos(s), c, h, tourne=round((180 - a) if dedans else -a, 3), etroit=etroit, **k)
arc_l("FUEL TANK SELECTOR", 46.9, 3.3, 3.8, etroit=.955, style="gras")
def secteur(a0, a1, r0, r1, rc=1.1):
    """secteur de couronne aux coins arrondis, autour de son milieu ; rend (u, v, contour)"""
    A = [(r1 * math.sin(t), r1 * math.cos(t)) for t in np.radians(np.linspace(a0, a1, 15))]; B = [(r0 * math.sin(t), r0 * math.cos(t)) for t in np.radians(np.linspace(a1, a0, 15))]; P = A + B; c = coins(P, [rc] + [0] * 13 + [rc, rc] + [0] * 13 + [rc], 4); m = np.mean(P, 0); return float(m[0]), float(m[1]), [tuple(map(float, p)) for p in c - m]
for a0, a1, t in ((-65., -37., "L"), (37., 65., "R")):
    u, v, c = secteur(a0, a1, 42.6, 49.7); met("dessin", FA, u, v, [dict(poly=c)]); a = (a0 + a1) / 2; s = math.radians(a); met("texte", FA, 46.1 * math.sin(s), 46.1 * math.cos(s), t, 4.6, couleur="noir", tourne=-a, n=.1, nuit=False)
for sg, y in ((-1, (16.0, 11.0, 7.6, 2.2)), (1, (15.2, 10.6, 6.8, 1.4))):
    for t, v, r in (("553L", y[0], 46.6), ("146", y[2], 46.6), ("us gal", y[3], 46.5)): met("texte", FA, sg * math.sqrt(r * r - v * v), v, t, 2.35 if t != "us gal" else 2.25, etroit=.95 if t == "us gal" else 1.)
    x = math.sqrt(46.6 ** 2 - y[1] ** 2); met("trait", FA, [(sg * x - 3., y[1]), (sg * x + 3., y[1])], .4)
met("arc", FA, 0, 0, 46.2, 172.7, 201.3, 6.7, couleur="rouge"); arc_l("OFF", 46.2, 187., 3.6, dedans=True, n=.1)
met("arc", FA, 0, 0, 46.2, 104.5, 160.6, 6.0, couleur="rouge"); s = math.radians(160.6); met("dessin", FA, 46.2 * math.sin(s), 46.2 * math.cos(s), [dict(poly=[(4.4, .15), (-4.4, .15), (0, -5.4)], couleur="rouge")], tourne=-160.6 + 90); arc_l("PULL TO CLOSE", 46.2, 131.5, 3.1, dedans=True, esp=.25, n=.1)
# ------------------------------------------------------------------ pommeau : lettres posees sur sa surface, le long d'une marche
ML = m_levier(TH_IDLE)
def pas(p, d, l):
    """avance de l mm sur la surface dans la direction d ; rend (point, direction transportee, normale)"""
    n = MO.Nor(MO.inv(p[None]))[0]; d = d - (d @ n) * n; d /= np.linalg.norm(d); k = max(1, int(abs(l) / .5 + 1)); s = l / k
    for _ in range(k):
        q = p + s * d; e = np.cross(n, d); ab = MO.inv(q[None], [d, e], lambda P, c=q: np.linalg.norm(P - c, axis=1) < 9)[0]; p = MO.S(ab[None])[0]; n = MO.Nor(ab[None])[0]; d = d - (d @ n) * n; d /= np.linalg.norm(d)
    return p, d, n
def repere(p, d, n): M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = d, np.cross(n, d), n, p; return ML @ M
def ligne(t, c, d, h, esp=0., n=.1):
    w = [av(x, h, "gras") + esp for x in t]; x = np.cumsum([0] + w)[:-1] + np.array(w) / 2 - sum(w) / 2
    for a, q in zip(t, x):
        if a != " ": met("texte", repere(*pas(c, d, q)), 0, 0, a, h, style="gras", noeud="CON_001", nuit=False, n=n)
sur = lambda x, z: MO.S(MO.inv(np.array([[x, 187., z]]), [[1, 0, 0], [0, 0, 1]], lambda P: P[:, 1] > 172))[0]
ca = sur(16.7, -29.6); ligne("AT DISC", ca, np.array([1., 0, 0]), 3.8, .3, n=.16)
ct = sur(-20.9, -16.9); dt = np.array([.37, 0, -.93]); ligne("TO/GA", ct, dt, 3.7)
p, d, n = pas(ct, dt, 0.); up = np.cross(n, d)
for a, b in ((0., 1.35), (1.35, 2.7), (2.7, 4.1)):      # fleche vers la gauche, en trois bandes qui suivent la courbure
    q, u_, m = pas(p, up, 1.85 + 2.0 + (a + b) / 2); f = lambda z: 4.2 * (1 - z / 4.1); g = (a + b) / 2; P = [(-f(a), a - g), (f(a), a - g), (f(b), b - g), (-f(b), b - g)]; P = P[:3] if f(b) < 1e-6 else P; met("dessin", repere(q, np.cross(u_, m), m), 0, 0, [dict(poly=[tuple(map(float, z)) for z in P])], noeud="CON_001", nuit=False, n=.1)
# ------------------------------------------------------------------ etiquette de la sangle
MS = MO.sol(MO.X_SG, MO.Y_SG[0]); la, Lb, y0 = 15.24, 86.4, -6.35; b = arrondi([(-la + .9, y0 - Lb + 11.4), (-la + 11.4, y0 - Lb + .9), (la - .9, y0 - Lb + .9), (la - .9, y0 - .9), (-la + .9, y0 - .9)], 1.6, 4); met("trait", MS, b, .75, couleur="rouge", boucle=True, noeud="SOL_002", nuit=False, n=1.9)
for t, x in (("LDG GEAR", 8.4), ("EMERGENCY", 0.), ("ACCESS PULL", -8.4)): texte(MS, x, y0 - 7.5, t, 5.6, couleur="rouge", tourne=-90, align="gauche", noeud="SOL_002", nuit=False, n=1.9)
json.dump(L, open(os.path.dirname(os.path.abspath(__file__)) + "/../brouillon/etiquettes.json", "w", encoding="utf-8")); print(len(L), "inscriptions")
