# -*- coding: utf-8 -*-
"""Volumes en place : volants, colonnes, boutons, palonniers. Premiere forme basse, sans textures."""
import sys, os, math; S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/"; sys.path[:0] = [S + "socle", S + "zones/volants/src"]
from atelier import *
import pieces as P, matieres as MA, rendu as RE, repere as R, geo
from cotes import *
import json
Vd = S + "zones/volants/"; vide(); LI = json.load(open(Vd + "travail/lignes.json"))
Ml = {k: R.cadre((k * XV, YV, AV), (1, 0, 0), (0, 1, 0), (0, 0, 1)) for k in (1, -1)}; MIR = np.diag([-1., 1, 1, 1])
def loc(o, z, x=(1, 0, 0)): z = unit(z); x = np.asarray(x, float); x = unit(x - (x @ z) * z); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, o; return M
def grille(G, fin, boucle=True, bouts=(False, False)): return P.nappe(np.asarray(G, float), fin, boucle, 0, bouts)
# ---------------- peau : grille de quadrangles de grilles.py, soudee
def peau(double=True):
    g = np.load(Vd + "travail/grille_bas.npz"); A, pil, nez = (g[k].astype(float) for k in ("A", "pil", "nez")); m, n = A.shape[0], A.shape[1] - 1; mp, h = pil.shape[0], pil.shape[1] - 1; V = [A[:, :n].reshape(-1, 3)]; k = m * n; ia = np.arange(k).reshape(m, n)
    ip = np.zeros((mp, h + 1), int); ip[0] = ia[-1, np.arange(h + 1) % n]; ip[1:] = k + np.arange((mp - 1) * (h + 1)).reshape(mp - 1, h + 1); V.append(pil[1:].reshape(-1, 3)); k += (mp - 1) * (h + 1)
    iz = np.zeros((mp, h + 1), int); iz[1:-1, 1:-1] = k + np.arange((mp - 2) * (h - 1)).reshape(mp - 2, h - 1); iz[0] = ia[-1, (n - np.arange(h + 1)) % n]; iz[:, 0], iz[:, -1], iz[-1] = ip[:, 0], ip[:, -1], ip[-1]; iz[0, 0], iz[0, -1] = ip[0, 0], ip[0, -1]; V.append(nez[1:-1, 1:-1].reshape(-1, 3)); V = np.vstack(V); F, M = [], []
    for i in range(m - 1):
        for q in range(n): F.append((ia[i, q], ia[i, (q + 1) % n], ia[i + 1, (q + 1) % n], ia[i + 1, q])); M.append("cuir_noir" if 11 <= i < 23 else "noir_satin")
    for I, inv in ((ip, 0), (iz, 1)):
        for i in range(mp - 1):
            for q in range(h): f = (I[i, q], I[i, q + 1], I[i + 1, q + 1], I[i + 1, q]); F.append(f[::-1] if inv else f); M.append("noir_satin")
    F = [tuple(int(x) for x in f) for f in F]
    if double: N = len(V); V2 = V * [-1, 1, 1]; ren = np.arange(N) + N; ren[:n] = np.arange(n); F = F + [tuple(int(ren[x]) for x in f[::-1]) for f in F]; M = M + M; V = np.vstack([V, V2]); garde = np.r_[np.arange(N), np.arange(N + n, 2 * N)]; no = np.full(2 * N, -1); no[garde] = np.arange(len(garde)); V = V[garde]; F = [tuple(int(no[x]) for x in f) for f in F]
    p = Piece(); return p.ajoute(V, F, [[(V[i][0], V[i][1]) for i in f] for f in F], M)
CORPS = peau()
# ---------------- ecusson
def contour(nom, n=48):
    q = np.array(LI[nom]); c = (q.max(0) + q.min(0)) / 2; q = q - c; a = np.arctan2(q[:, 1], q[:, 0]); o = np.argsort(a); a, r = a[o], np.hypot(*q[o].T); t = np.linspace(-np.pi, np.pi, n, endpoint=False) + np.pi / n; f = lambda x: np.interp(x, a, r, period=2 * np.pi); rr = (f(t) + f(np.pi - t)) / 2; return np.c_[rr * np.cos(t), rr * np.sin(t)]
reb, rai = contour("rebord"), contour("rainure"); cent = lambda c, k: c * k
MB = loc(BADGE_C, BADGE_N, (-1, 0, 0))                    # X vers la droite du pilote, Y haut, Z pilote
anneaux = [(reb * 1.0, -9.0), (reb, -.9), (reb * .985, 0.0), (rai * 1.012, 0.0), (rai * 1.0, -.7), (rai * .985, -.35)]
BADGE = grille([np.c_[c, np.full(len(c), h)] for c, h in anneaux], "noir_mat", True, (False, True)).T(MB)
LET = {"T": [[(-27.3, 7.2), (-10.4, 7.2), (-11.2, 4.9), (-16.6, 4.9), (-18.6, 0), (-21.5, 0), (-19.5, 4.9), (-28.1, 4.9)]], "B": [[(-9.4, 7.2), (6.6, 7.2), (7.6, 5.6), (6.6, 4.0), (5.2, 3.4), (6.0, 2.2), (4.6, 0), (-12.2, 0)]], "M": [[(8.6, 7.2), (26.4, 7.2), (27.2, 6.0), (24.8, 0), (21.6, 0), (23.6, 4.9), (18.6, 4.9), (16.6, 0), (13.6, 0), (15.6, 4.9), (10.8, 4.9), (8.8, 0), (5.9, 0)]]}
LOGO = somme([geo.extrusion([(x, y - 3.4) for x, y in c], -.4, -.1, fin="alu_satine") for l in LET.values() for c in l]).T(MB)
# ---------------- platines et boutons
def cone(d, h=2.7, ri=6.6, fin="alu_anodise_noir"): r = d / 2; return P.tour([(r, -2.5), (r, .55), (r - .5, 1.0), (ri + .6, h), (ri, h), (ri, h - 1.5)], 32, fin, dessus=False)
def plat(d, ri=4.0, fin="alu_anodise_noir"): r = d / 2; return P.tour([(r, -2.0), (r, .35), (r - .35, .7), (ri, .7), (ri, -.6)], 32, fin, dessus=False)
def bouton(r, z0, z1, fin, creux=True): c = min(.7, r * .15); return P.tour([(r, z0), (r, z1 - c), (r - c, z1), (r * .42, z1), (r * .30, z1 - .5)] if creux else [(r, z0), (r, z1 - c), (r - c, z1)], 28, fin)
def trim():
    r = 11.8; pas = [(r, .9), (r, 23.5)]; q = r; z = 23.5
    for i in range(5): q -= .62; pas += [(q + .12, z), (q + .05, z + .85)]; z += .85
    pas += [(6.6, z), (6.2, z - 1.2)]; return P.tour(pas, 40, "noir_satin", dessus=False) + P.tour([(6.1, z - 1.3), (5.75, z + 1.2), (5.0, z + 1.3), (4.9, z + 2.5), (4.0, z + 2.6), (3.9, z + 3.9), (3.0, z + 4.1), (2.6, z + 3.6)], 28, "noir_satin")
BT = {}                                                    # code gauche -> (piece, centre local, normale, enfonce mm)
def met(nom, pl, piece, miroir=False): c, n = pl[0] * ([-1, 1, 1] if miroir else 1), pl[1] * ([-1, 1, 1] if miroir else 1); BT[nom] = (piece.T(loc(c, n, (-1, 0, 0))), c, n)
FIXE = CORPS + BADGE
for pl, f, mi in ((DISC, cone(22.4), 0), (CWS, plat(19.6), 0), (CHECK, cone(22.4), 1), (DISC, cone(22.4), 1), (CWS, plat(19.6), 1), (TRIM, P.tour([(15., -1.5), (15., .5), (14.5, .9), (11.0, .9), (11.0, .2)], 40, "alu_anodise_noir", dessus=False), 0)):
    m = [-1, 1, 1] if mi else [1, 1, 1]; FIXE = FIXE + f.T(loc(pl[0] * m, pl[1] * np.array(m), (-1, 0, 0)))
met("TRIM", TRIM, trim()); met("DISC", DISC, bouton(6.2, .4, 6.7, "rouge_vif")); met("CWS", CWS, bouton(3.75, -.5, 3.0, "noir_satin", False)); met("CHECK", CHECK, bouton(5.1, .4, 6.2, "noir_brillant"), True); met("IDENT", DISC, bouton(5.1, .4, 5.4, "noir_brillant"), True); met("TIMER", CWS, bouton(3.75, -.5, 3.3, "noir_satin", False), True)
CODE = {1: dict(TRIM="VOL_002", DISC="VOL_003", CWS="VOL_004", CHECK="VOL_007", IDENT="VOL_009", TIMER="VOL_010"), -1: dict(TRIM="VOL_013", DISC="VOL_014", CWS="VOL_015", CHECK="VOL_018", IDENT="VOL_020", TIMER="VOL_021")}
for k in (1, -1):
    v = "VOL_001" if k > 0 else "VOL_012"; m = np.eye(4) if k > 0 else MIR
    corps = (FIXE if k > 0 else FIXE.T(MIR)) + LOGO; o = objet(corps, v, Ml[k], "BAS"); P.attache(v, v + "_COLONNE")
    for n, (p, c, nn) in BT.items(): P.attache(objet(p.T(m), CODE[k][n], Ml[k], "BAS"), v)
    # colonne : cone du moyeu, collier, tube (axe AXE), coulisse
    A = loc((0, 0, 0), AXE, (1, 0, 0)); col = P.tour([(31, 50), (30, 56), (24.5, 66), (24.0, 68)], 40, "noir_satin", dessus=False).T(A) + P.tour([(22.5, 66), (22.5, 74.5), (22.0, 75), (19.0, 75)], 40, "noir_mat", dessus=False).T(A) + P.tour([(19.0, 60), (19.0, 300)], 40, "noir_brillant").T(A)
    objet(col.T(m), v + "_COLONNE", Ml[k], "BAS")
    # bague de guidage fixe derriere la tole
    B = R.cadre((k * TROU[0], TROU[1], TROU[2]), (-k, 0, 0), np.cross(-AXE, (-k, 0, 0)), -AXE) if 0 else None; Mt = R.cadre((k * TROU[0], TROU[1], TROU[2]), (1, 0, 0), (0, 1, 0), (0, 0, 1)); bg = P.tour([(34, 3.0), (34, 5.0)], 48, "noir_mat", dessus=False).T(A) + P.tour([(23.35, 40), (23.35, 3.6), (23.9, 3.1), (34, 3.1)], 48, "noir_mat", dessus=False).T(A); objet(bg, v + "_FIXE", Mt, "BAS")
# ---------------- palonniers
def bande(prof, l, fin, e=5.0, prof_l=None):
    """plaque suivant un profil (y, a) mm, largeur l (ou par point), epaisseur e vers le nez"""
    q = np.array(prof, float); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; n *= np.sign(n[:, 1])[:, None]; L = np.broadcast_to(np.asarray(l if prof_l is None else prof_l, float), (len(q),)); r = 3.0; G = []
    for (y, a), (ny, na), w in zip(q, n, L): W = w / 2; G.append([(-W, y + ny * e, a + na * e), (-W, y + ny * r * .5, a + na * r * .5), (-W + r * .6, y, a), (W - r * .6, y, a), (W, y + ny * r * .5, a + na * r * .5), (W, y + ny * e, a + na * e)])
    G = np.array(G); return grille(G, fin, True, (True, True))
for s, (c0_, noms) in {1: (PX, ("PAL_001", "PAL_002", "PAL_003", "PAL_004")), -1: (-PX, ("PAL_006", "PAL_007", "PAL_008", "PAL_009"))}.items():
    for i, dx in enumerate((PDX, -PDX)):
        M = R.cadre((c0_ + dx, PY, PA), (1, 0, 0), (0, 1, 0), (0, 0, 1)); bl = [(-34, -9), (-30, -13), (-15, -11.5), (0, -9), (14, -6), (19, -3), (21, 3)]; pb = bande(bl, 102, "plastique_anthracite", 16.); vers = -1 if dx > 0 else 1
        axe = P.tour([(4, -4), (4, 24)], 12, "acier_zingue", dessous=True).T(loc((vers * 45, 0, 4), (vers, 0, 0), (0, 1, 0))); objet(pb + axe, noms[2 * i], M, "BAS")
        up = [(24, 1), (34, 7), (48, 13), (66, 17), (86, 18.5), (102, 17), (110, 13), (113, 8), (118, 6.5), (138, 9.5), (142, 13)]; P.attache(objet(bande(up, 95, "plastique_anthracite", 6., prof_l=[100, 98, 96, 95, 94, 92, 89, 87, 86, 86, 85]), noms[2 * i + 1], M, "BAS"), noms[2 * i])
    # caisson central
    M = R.cadre((s * COL_X, PLANCHER, COL_A), (1, 0, 0), (0, 1, 0), (0, 0, 1)); hy = (COL_Y - PLANCHER) * 25.4; r = 25; pr = [(0, 0), (hy - r, 0)] + [(hy - r + r * math.sin(t), r - r * math.cos(t)) for t in np.linspace(0, math.radians(70), 7)]; y1, a1 = pr[-1]; pr += [(y1 + (175 - a1) * math.tan(math.radians(20)), 175)]; W = COL_L / 2
    q = np.array(pr); G2 = [[(-W, 0.0, a), (-W, y - 2 if y > 2 else 0, a), (-W + 2, y, a), (W - 2, y, a), (W, y - 2 if y > 2 else 0, a), (W, 0.0, a)] for y, a in q]; f = grille(np.array([[(-W, y, a), (W, y, a)] for y, a in q]), "noir_satin", False)
    cote = Piece()
    for sx in (-1, 1): poly = [(y, a) for y, a in q] + [(0, 175)]; Vv = [(sx * W, y, a) for y, a in poly]; F_ = [tuple(range(len(Vv)))]; F_ = F_ if sx < 0 else [tuple(reversed(F_[0]))]; cote.ajoute(Vv, F_, [[(Vv[i][2], Vv[i][1]) for i in F_[0]]], "noir_satin")
    objet(f + cote, "PAL_001_FIXE" if s > 0 else "PAL_006_FIXE", M, "BAS")
print("triangles provisoires", sum(tris(o) for o in coll("BAS").objects))
sauve(Vd + "travail/volumes.blend"); MA.habille(); RE.prepare("studio"); RE.montre(haut=False); im = Vd + "travail/images/"; os.makedirs(im, exist_ok=True)
RE.oeil(im + "vol_oeil.png", 0, -22); RE.vise((XV, 11.0, -119.5), im + "vol_volant.png", d=620, cap=-28, site=18, champ=36); RE.vise((PX, -10, -105.5), im + "vol_pal.png", d=900, cap=0, site=46, champ=32)
