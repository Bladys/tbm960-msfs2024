# -*- coding: utf-8 -*-
"""superieur.py : le panneau superieur (tole bombee, commandes, barre de coupure, garde d'ENGINE MODE, plaquette de la balise) et ses gravures."""
from forme import *
from donnees import *
B = R.PLANS["superieur"]; m_ = lambda arc, s, n=0.0, t=0.0: B.M(-arc, s, n, t)

# places retenues (arc, s) : releve commun des trois vues
SUP = {1: (268.5, 32.1), 2: (236.6, 33.6), 3: (206.7, 34.4), 4: (191.4, 34.4), 5: (176.1, 34.4), 6: (140.8, 34.5), 7: (108.2, 34.4), 8: (92.9, 34.4), 9: (70.6, 49.9), 10: (55.6, 49.9), 12: (19.6, 27.6), 13: (-14.1, 27.6), 14: (-71.6, 30.6), 16: (-87.4, 32.4),
       17: (-115.0, 31.4), 18: (-130.4, 32.7), 19: (-146.3, 32.7), 20: (-172.9, 32.6), 21: (-209.6, 31.8)}
FENTES = [(40.4, 29.9), (-42.0, 29.9)]; ELT = (-250.6, 29.3)
PIVOT = (-.8, 14.5, -33.5); TH0, TH1, RB = 31.8, 14.5, 66.0                      # barre : arc, s, n du pivot ; angles relevee et baissee ; distance du tube


def tole_bombee():
    b = BORD; u0, u1, v0, v1 = b["u0"] - 3, b["u1"] + 3, b["v0"] - 3, b["v1"] + 3; c = subdivise(rect(u1 - u0, v1 - v0, b["r"] + 3, (u0 + u1) / 2, (v0 + v1) / 2, 15), 11.5); T = []
    for k in (1, 9, 10, 16, 18, 19): a, s = SUP[k]; T.append(cercle(-a, s, 4.5, 10))
    pr = lambda M, l, h, x=0.0, y=0.0: [tuple(float(q) for q in B.uv((M @ np.array([x + i * l / 2, y + j * h / 2, 0, 1]))[:3])[:2]) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]      # rectangle droit dans le repere de la piece posee (la tole bombee est de biais)
    for k in (3, 4, 5, 7, 8): T.append(pr(m_(*SUP[k]), 12.8, 19.2))
    for a, s in FENTES: T.append([(x - a, y + s) for x, y in capsule(8.0, 28.0, 4)])
    T.append(pr(m_(*ELT), 28.0, 46.0))
    co = [(-LIM[2], v0), (-LIM[2], v1)], [(-LIM[4], v0), (-LIM[4], v1)]; V, F = peau(c, T, (11.6, 23.0), coupes=co); dec = lambda q: 0.0 if q < -LIM[2] else (800.0 if q < -LIM[4] else 1600.0)
    p = Piece(); U = [[(V[i][0] + dec(V[list(f)].mean(0)[0]), V[i][1]) for i in f] for f in F]; p.ajoute([B.p(x, y, 0.0) for x, y in V], F, U, "planche_satin"); o = objet(p, "SUP_PANNEAU", None, BA); quadrangles(o, 1.6); ponderees(o); return o


def fonds():
    """Fonds noirs a 2,6 mm derriere la tole, sous les basculeurs et les poussoirs : sans eux on voit au travers par le jeu des touches."""
    p = Piece(); z = -2.6; X = lambda ks: [-SUP[k][0] for k in ks]; L = [(min(X(ks)) - 9.4, max(X(ks)) + 9.4, 34.4 - 13.0, 34.4 + 13.0) for ks in ((3, 4, 5), (7, 8))] + [(-SUP[k][0] - 7.2, -SUP[k][0] + 7.2, SUP[k][1] - 7.2, SUP[k][1] + 7.2) for k in (1, 9, 10, 16, 18, 19)]
    for i, (x0, x1, y0, y1) in enumerate(L):
        n = max(1, int(math.ceil((x1 - x0) / 24))); xs = np.linspace(x0, x1, n + 1)
        for a, b in zip(xs, xs[1:]): p.ajoute([B.p(a, y0, z), B.p(b, y0, z), B.p(b, y1, z), B.p(a, y1, z)], [(0, 1, 2, 3)], [[(a, y0 + 60 * i), (b, y0 + 60 * i), (b, y1 + 60 * i), (a, y1 + 60 * i)]], "noir_mat")
    o = objet(p, "SUP_FONDS", None, BA); soude(o, .01); ponderees(o); return o


def a_l_endroit(p, cz=2.0):
    """Tourne vers l'exterieur les faces d'une touche ouverte dessous (le dessus vers le pilote, les flancs vers le dehors)."""
    V = np.asarray(p.v, float); F, U = [], []
    for f, u in zip(p.f, p.uv):
        c = V[list(f)].mean(0); n = sum(np.cross(V[f[i]] - V[f[0]], V[f[i + 1]] - V[f[0]]) for i in range(1, len(f) - 1)); n = n / max(np.linalg.norm(n), 1e-12); ok = n[2] > 0 if abs(n[2]) > .3 else n[:2] @ c[:2] > 0; F.append(f if ok else tuple(reversed(f))); U.append(u if ok else list(reversed(u)))
    p.f, p.uv = F, U; return p


def basculeur(l=15.0, *a):
    """Basculeur plat du socle, touche tournee a l'endroit et un peu plus etroite (15 mm : les cadres voisins ne se touchent pas)."""
    f = P.inverseur_plat(l, *a)
    for q in (f.bas, f.haut): q["MOBILE"] = a_l_endroit(q["MOBILE"])
    return f


def pied_fin(f, k0=.6, zb=2.35):
    """Pied du levier aminci (k0) sous 5,5 mm et arrete a zb au-dessus du fond : il passe dans le canon aux deux butees."""
    for q in (f.bas, f.haut): V = np.asarray(q["MOBILE"].v, float).copy(); k = k0 + (1 - k0) * np.clip((V[:, 2] - 2.5) / 4.5, 0, 1); V[:, :2] *= k[:, None]; V[:, 2] = np.maximum(V[:, 2], zb); q["MOBILE"].v = V
    return f


def levier_ap():
    """Levier chrome d'AP / TRIMS : pied rouge orange au fond du canon."""
    f = pied_fin(P.inverseur_levier(20.0, "chrome"), 1.0, 2.5); f.cle = ("levier_ap",)
    for q, n in ((f.bas, 12), (f.haut, 48)):
        q["FIXE"] = q["FIXE"] + P.tour([(3.75, 3.9), (2.8, 1.95), (2.8, 1.68)], n, "orange_rouge", dessus=True); m = q["MOBILE"]; V = np.asarray(m.v, float); m.m = ["orange_rouge" if V[list(f_)][:, 2].mean() < 4.6 else a for f_, a in zip(m.f, m.m)]
    return f


def commandes():
    p = lambda k: m_(*SUP[k]); bl = P.poussoir_rond(couleurs=("BLANC",)); bv = P.poussoir_rond(couleurs=("BLEU", "VERT"))
    for k in (1, 9, 10, 19): bl.pose("SUP_%03d" % k, p(k), noms={"LUM_BLANC": "SUP_%03d_LUM" % k})
    for k in (16, 18): bv.pose("SUP_%03d" % k, p(k))
    P.bouton_molete(16.0, 17.0).pose("SUP_002", p(2), positions={"OFF": -125, "TAXI": -90, "LDG": -55}); P.bouton_molete(16.0, 17.0).pose("SUP_006", p(6), positions={"MINI": -150, "MAXI": 150})
    f = basculeur()
    for k in (3, 4, 5, 7, 8): f.pose("SUP_%03d" % k, p(k), positions={"OFF": -8, "ON": 8})
    q = OFF_; f = pied_fin(P.inverseur_levier(25.0, "ogive")); f.pose("SUP_012", p(12), positions={"OFF": -q, "BATT": 0, "GPU": q}); f.pose("SUP_013", p(13), positions={"OFF": -q, "MAIN": 0, "ST_BY": q})
    P.inverseur_levier(17.6, "bout_blanc").pose("SUP_014", m_(*SUP[14], 1.0), positions={"OFF": -q, "RUN": q}); f = P.inverseur_levier(18.0, "noir"); f.pose("SUP_017", p(17), positions={"OFF": -q, "ON": 0, "AUTO": q}); f.pose("SUP_020", p(20), positions={"OFF": -q, "ON_ABORT": q})
    levier_ap().pose("SUP_021", p(21), positions={"OFF": -q, "AP_OFF": 0, "ON": q})
    for m in P.MOUVEMENTS:
        if m["noeud"] == "SUP_020": m["rappel"] = True


# ------------------------------------------------------------------ barre de coupure
def _fente(n, inc=0.0):
    """Entourage en relief d'une fente et son puits noir, incline de inc (mm de x par mm de z) : les flasques y descendent droit."""
    e = lambda d: capsule(9.2 - 2 * d, 29.4 - 2 * d, n); f = plan3(e(2.05), -14.0); f[:, 0] += inc * -14.95; return empile([plan3(e(0), 0), plan3(e(0), .9), plan3(e(.35), 1.25), plan3(e(1.75), 1.25), plan3(e(2.05), .95), f], fins=["noir_satin"] * 4 + ["noir_mat"], haut="noir_mat")


def _bras(n, ch):
    """Flasque de la barre, dans le plan (t, r) : large dans la fente, rond autour du tube. Epaisseur 3 mm suivant X."""
    c = [(-2.8, 29.0), (3.5, 29.0), (3.9, 42.0)] + [(5.3 * math.cos(t), RB + 5.3 * math.sin(t)) for t in np.radians(np.linspace(-12, 192, n))] + [(-6.2, 47.0), (-3.5, 33.5)]; return bloc(c, [(0, -1.5 + 0), (0, 1.5 - ch), (ch, 1.5)], "noir_satin", bas=True) if ch else bloc(c, [(0, -1.5), (0, 1.5)], "noir_satin", bas=True)


def joint(o, *autres):
    """Reunit des objets deja deplies dans le premier."""
    bpy.ops.object.select_all(action="DESELECT")
    for q in (o, *autres): q.select_set(True)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); return o


def barre():
    M = B.M(-PIVOT[0], PIVOT[1], PIVOT[2]); t = math.radians(TH0); L = 39.7
    # (x, t, r) -> repere de la barre (X droite, Y haut, Z pilote), relevee
    A = np.eye(4); A[:3, 0], A[:3, 1], A[:3, 2] = (0, math.cos(t), -math.sin(t)), (0, math.sin(t), math.cos(t)), (1, 0, 0)      # colonnes : t, r, x
    if np.linalg.det(A[:3, :3]) < 0: A[:3, 2] *= -1
    def ens(q):
        h = q == "haut"; n = 24 if h else 9; p = Piece()
        for s in (-1, 1): T = np.eye(4); T[0, 3] = s * 41.2; p = p + _bras(n, 0).T(T @ A)
        c = np.eye(4); c[:3, 3] = (0, RB * math.sin(t), RB * math.cos(t))
        if h:
            X = [-L]; f = []; o_, k_ = 8.6, 7.5; x = -(5 * o_ + 4 * k_) / 2; X.append(x); f.append("noir_brillant")
            for i in range(9): w = o_ if i % 2 == 0 else k_; x += w; X.append(x); f.append("orange_barre" if i % 2 == 0 else "noir_brillant")
            X.append(L); f.append("noir_brillant"); Y, G_ = [X[0]], []
            for i in range(len(f)): Y.append(X[i + 1]); G_.append(f[i])
            tb = tube_x(0, 0, 4.75, 72, None, G_, Y, (False, False))
        if h: p = p + tb.T(c)
        for s in (-1, 1): p = p + tube_x(*((42.7, 43.3) if s > 0 else (-43.3, -42.7)), 1.6, 40 if h else 10, "acier", bouts=(s < 0, s > 0)).T(c)
        return p
    o = objet(ens("bas"), "SUP_011", M, BA); biseaute(o, .45, 1, 50); sans_ngones(o); deplie(o, 40); c = np.eye(4); c[:3, 3] = (0, RB * math.sin(t), RB * math.cos(t)); tb = P.tour([(4.75, -L), (4.75, L)], 16, "noir_brillant", dessus=False); tb.uv = [[(a + 400, b) for a, b in f] for f in tb.uv]; joint(o, objet(tb.T(c @ rot("Y", 90)), "SUP_011_TUBE", M, BA)); ponderees(o); h = objet(ens("haut"), "SUP_011__H", M, HA); biseaute(h, .55, 4, 50); h.data.set_sharp_from_angle(angle=math.radians(40)); U, V, N_, _ = B.axes(-PIVOT[0], PIVOT[1]); P.note_mouvement("SUP_011", "rotation", U, B.p(-PIVOT[0], PIVOT[1], PIVOT[2]), {"HAUT": 0, "BAS": round(TH0 - TH1, 2)})
    fb, fh = Piece(), Piece(); I = np.linalg.inv(m_(*FENTES[0]))
    for a, s in FENTES: T = I @ m_(a, s); d = np.linalg.inv(m_(a, s)[:3, :3]) @ M[:3, 2]; fb = fb + _fente(6, d[0] / d[2]).T(T); fh = fh + _fente(24, d[0] / d[2]).T(T)
    paire("SUP_011_FIXE", m_(*FENTES[0]), fb, fh, bis_haut=None)


# ------------------------------------------------------------------ garde d'ENGINE MODE
YP, ZP = 18.6, 13.2                                      # charniere : au-dessus de l'axe du levier, hauteur
PROFIL = [(-3.1, 6.4), (-3.1, 4.6), (2.2, 4.0), (3.1, 1.6), (3.1, -1.7), (-1.5, -3.6), (-.9, -5.8), (6.8, -5.2), (9.0, -2.6), (17.1, -2.0), (20.6, -9.2), (26.2, -9.2), (27.3, 3.2), (24.8, 6.4)]      # (d vers le bas depuis la charniere, h), garde fermee


# garde d'ESS BUS TIE (F-HAHF et F-WWRJ, cameras calees) : meme largeur et meme hauteur, 8,7 mm plus longue, dessus plat jusqu'au bout, fenetre plus longue, face du bout courte
PROFIL_L = [(-3.1, 6.4), (-3.1, 4.6), (2.2, 4.0), (3.1, 1.6), (3.1, -1.7), (-1.5, -3.6), (-.9, -5.8), (6.8, -5.2), (9.0, -2.6), (30.0, -2.4), (31.6, -4.2), (35.5, -4.2), (36.0, 5.7), (35.3, 6.4)]


def _garde(haut_, longue=False):
    """Capot rouge : deux joues, dessus, pan coupe et face du bout, 1 mm d'epaisseur, fenetre sur le bout blanc du levier."""
    w, e = 6.5, 1.0; d = PROFIL_L if longue else PROFIL; J = [np.array([-q[0], q[1]]) for q in d]              # (y local, z local), charniere a l'origine
    c = np.array(J); c = c if aire(c) > 0 else c[::-1]; p = Piece()
    # joues : (y, z) dans des plans x = constante
    for s in (-1, 1):
        A = np.eye(4); A[:3, 0], A[:3, 1], A[:3, 2] = (0, 1, 0), (0, 0, 1), (1, 0, 0); T = np.eye(4); T[0, 3] = s * (w - e / 2); V, F = peau(c, (), (60, 60), "rouge_garde"); n = len(V); V3 = [(a, b, e / 2) for a, b in V] + [(a, b, -e / 2) for a, b in V]; F3 = list(F) + [tuple(reversed([i + n for i in f])) for f in F]; m = len(c)
        for i in range(m): j = (i + 1) % m; F3.append((i, i + n, j + n, j))
        p = p + Piece().ajoute(V3, F3, [[(0.0, 0.0)] * len(f) for f in F3], "rouge_garde").T(T @ A)
    # dessus, pan et bout entre les joues : bande pliee d'epaisseur e, fenetre dans le dessus
    li = w - e; ex = [(3.1, 6.4), (-24.8, 6.4), (-27.3, 3.2), (-26.2, -9.2)]; it = [(3.1, 5.4), (-24.35, 5.4), (-26.2, 3.0), (-25.2, -9.2)]; f0, f1, fw = -8.9, -12.3, 3.1
    if longue: ex = [(3.1, 6.4), (-35.3, 6.4), (-36.0, 5.7), (-35.6, -2.2)]; it = [(3.1, 5.4), (-34.8, 5.4), (-35.0, 5.2), (-34.6, -2.2)]; f1 = -16.4
    def ruban(pts, sens):
        V, F = [], []; X = [-li, -fw, fw, li]; pp = [pts[0], (f0, pts[0][1]), (f1, pts[0][1])] + list(pts[1:])
        for y, z in pp: V += [(x, y, z) for x in X]
        for i in range(len(pp) - 1):
            for j in range(3):
                if i == 1 and j == 1: continue
                f = (i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1); F.append(f if sens > 0 else tuple(reversed(f)))
        return V, F, len(pp)
    Ve, Fe, k = ruban(ex, 1); Vi, Fi, _ = ruban(it, -1); n = len(Ve); V = Ve + Vi; F = Fe + [tuple(a + n for a in f) for f in Fi]
    for j in range(3): F.append((j, j + 1, j + 1 + n, j + n)); a = (k - 1) * 4 + j; F.append((a + 1, a, a + n, a + 1 + n))      # chants du debut et de la fin
    q = [1 * 4 + 1, 1 * 4 + 2, 2 * 4 + 2, 2 * 4 + 1]
    for i in range(4): a, b = q[i], q[(i + 1) % 4]; F.append((a, a + n, b + n, b))
    # canon de charniere entre les oreilles, relie au dessus (forme haute ; la forme basse le recoit deplie a part)
    p = p + Piece().ajoute(V, F, [[(0.0, 0.0)] * len(f) for f in F], "rouge_garde"); return p + tube_x(-li, li, 2.4, 40, "rouge_garde", bouts=(True, True)) if haut_ else p


def _platine(haut_, etroite=False):
    c = [(-4.5, -14.4), (4.5, -14.4), (8.6, -6.9), (8.6, 7.2), (7.75, 9.4), (7.75, 22.6), (-7.75, 22.6), (-7.75, 9.4), (-8.6, 7.2), (-8.6, -6.9)]
    if etroite: c = [(-3.7, -15.0), (3.7, -15.0), (6.7, -5.0), (6.7, 11.5), (7.75, 13.5), (7.75, 22.6), (-7.75, 22.6), (-7.75, 13.5), (-6.7, 11.5), (-6.7, -5.0)]
    p = bloc(c, [(0, 0), (0, 1.0)], "noir_satin"); n = 32 if haut_ else 8
    for s in (-1, 1):                                    # oreilles de la charniere
        o = [(YP - 3.6, .55), (YP + 3.4, .55)] + [(YP + 3.4 * math.cos(t), ZP + 3.4 * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]; A = np.eye(4); A[:3, 0], A[:3, 1], A[:3, 2] = (0, 1, 0), (0, 0, 1), (1, 0, 0); T = np.eye(4); T[0, 3] = s * 7.2; p = p + bloc(o, [(0, -.5), (0, .5)], "noir_satin", bas=True).T(T @ A)
        T2 = np.eye(4); T2[:3, 3] = (0, YP, ZP); p = p + tube_x(*((7.7, 8.1) if s > 0 else (-8.1, -7.7)), 1.7, 40 if haut_ else 10, "noir_brillant", bouts=(s < 0, s > 0)).T(T2)
    p = p + P.coussin(6.2 if etroite else 7.4, 3.0, 1.4, [(0, 1.0), (0, 1.9), (.5, 2.5)], 6 if haut_ else 2, "noir_brillant", cy=-11.3); return p


def garde(code, M, ouverte=95, longue=False):
    """Garde rouge et sa platine posees autour de l'axe du levier (repere M, +Y vers la charniere)."""
    o = objet(_platine(False, longue), code + "_FIXE", M, BA); biseaute(o, .3, 1, 40); sans_ngones(o); deplie(o, 40); ponderees(o); h = objet(_platine(True, longue), code + "_FIXE__H", M, HA); biseaute(h, .35, 3, 40); h.data.set_sharp_from_angle(angle=math.radians(40))
    Mp = M @ tra(0, YP, ZP); o = objet(_garde(False, longue), code, Mp, BA, recalcul=True); soude(o, .01); biseaute(o, .3, 1, 40); sans_ngones(o); deplie(o, 40); tb = P.tour([(2.4, -5.5), (2.4, 5.5)], 10, "rouge_garde", dessus=True, dessous=True); tb.uv = [[(a + 300, b) for a, b in f] for f in tb.uv]; joint(o, objet(tb.T(rot("Y", 90)), code + "_CANON", Mp, BA)); ponderees(o)
    h = objet(_garde(True, longue), code + "__H", Mp, HA, recalcul=True); soude(h, .01); biseaute(h, .38, 4, 40); h.data.set_sharp_from_angle(angle=math.radians(40)); U = Mp[:3, 0] / np.linalg.norm(Mp[:3, 0]); P.note_mouvement(code, "rotation", -U, Mp[:3, 3], {"FERMEE": 0, "OUVERTE": ouverte})


# ------------------------------------------------------------------ balise de detresse
def balise():
    a, s = ELT; M = m_(a, s); c = lambda pa: rect(33, 51, 1.5, pas=pa); trou = [(5.2 - 5.1, -.4 - 7.4), (5.2 + 5.1, -.4 - 7.4), (5.2 + 5.1, -.4 + 7.4), (5.2 - 5.1, -.4 + 7.4)]
    for nom, ou, pa, ch in (("SUP_ELT", BA, 45, .3), ("SUP_ELT__H", HA, 10, .4)):
        o = objet(tole(c(pa), [trou], 1.2, ch, 0, "noir_satin", z=1.2, haut=ou == HA), nom, M, ou)
        if ou == BA: quadrangles(o); ponderees(o)
    # joues de protection : deux ailes bombees et deux traverses
    def joues(n):
        p = Piece()
        for q in (-1, 1): t = np.linspace(-1, 1, n); pr = [(-12.6, 1.1), (12.6, 1.1)] + [(12.6 * math.sin(math.pi / 2 * -x), 1.2 + 6.8 * math.cos(math.pi / 2 * x) ** .55) for x in t[1:-1]]; A = np.eye(4); A[:3, 0], A[:3, 1], A[:3, 2] = (0, 1, 0), (0, 0, 1), (1, 0, 0); T = np.eye(4); T[:3, 3] = (5.2 + q * 7.75, -.4, 0); p = p + bloc(pr, [(0, -1.2), (0, 1.2)], "noir_satin", bas=True).T(T @ A)
        for q in (-1, 1): p = p + boite(14.0, 2.0, 1.5, 5.2, -.4 + q * 10.2, 1.1)      # les bouts entrent de 0,45 mm dans les ailes
        return p
    o = objet(joues(9), "SUP_ELT_JOUES", M, BA); biseaute(o, .4, 1, 40); deplie(o, 50); ponderees(o); h = objet(joues(33), "SUP_ELT_JOUES__H", M, HA); biseaute(h, .5, 4, 40); h.data.set_sharp_from_angle(angle=math.radians(40))
    basculeur(11.3, 15.9, 6.0, 8.0, 1.0).pose("SUP_022", M @ tra(5.2, -.4, 1.2), positions={"TEST": -8, "ARM": 0, "ON": 8}); P.voyant_rond(5.0, 1.8, "ROUGE", "verre_rouge").pose("SUP_023", M @ tra(4.9, 13.6, 1.2), noms={"LUM_ROUGE": "SUP_023_LUM"})
    for i, (x, y) in enumerate(((-13.2, 21.95), (13.2, 21.95), (-13.2, -21.95), (13.2, -21.95))): P.vis_bombee(5.7, 1.9, 2.4, 1.6, "noir_satin").pose("SUP_ELT_VIS_%02d" % (i + 1), M @ tra(x, y, 1.2))
    for m in P.MOUVEMENTS:
        if m["noeud"] == "SUP_022": m["rappel"] = True; m["note"] = "rappel de TEST vers ARM"


# ------------------------------------------------------------------ gravures
def gravures(g):
    try: _gravures(g)
    finally:
        for e in g.L:                                    # la tole est cintree et faite de facettes : elle depasse jusqu'a 0,08 mm de la courbe ideale
            if e.get("plan") == "superieur": e["n"] = max(.12, e["n"])


def _gravures(g):
    b, h, r, ep = 1.4, 56.7, 2.6, .65       # 26/12 : la levre creme de la coque s'arrete a v -1,7 et 58,8 ; le filet du haut (59,4) etait cache dessous et le titre touchait le bord. Photo 02c du 960 : cadre ferme, noir tout autour
    arc = lambda cx, cy, a0, a1, k=4: [(cx + r * math.sin(math.radians(a)), cy + r * math.cos(math.radians(a))) for a in np.linspace(a0, a1, k + 1)]
    for i, (t, a) in enumerate(CADRES):
        x0, x1 = -LIM[i], -LIM[i + 1]; ht = 3.4; w = G.largeur(t, ht) + 9.5; m = -a; d = [(m + w / 2, b), (x1 - r, b)] + arc(x1 - r, b + r, 180, 90)[1:] + [(x1, h - r)] + arc(x1 - r, h - r, 90, 0)[1:] + [(x0 + r, h)] + arc(x0 + r, h - r, 0, -90)[1:]
        f = arc(x0 + r, b + r, -90, -180) + [(m - w / 2, b)]
        if i == 0: g.trait(B, d + f, ep)
        else: g.trait(B, d, ep); g.trait(B, f, ep)       # le montant de gauche est celui du cadre voisin
        g.texte(B, m, b, t, ht)
    for a, s, t, ht, al in TEXTES: g.texte(B, -a, s, t, ht, align=al)
    a, s = SUP[6]; q = np.radians(np.linspace(-38, -142, 15)); w = np.linspace(.25, 2.7, 15); ri = 12.6; P1 = [(-a + ri * math.sin(t), s + ri * math.cos(t)) for t in q]; P2 = [(-a + (ri + e) * math.sin(t), s + (ri + e) * math.cos(t)) for t, e in zip(q, w)]; g.dessin(B, -a, s, [dict(poly=[(x + a, y - s) for x, y in P1 + P2[::-1]], couleur="blanc")])
    M = m_(*SUP[14]); g.texte(M, 0, -8.7, "APEM", 1.9, n=1.06, couleur="gris", nuit=False)
    # balise
    M = m_(*ELT); k = dict(n=1.26, style="large_gras", nuit=False); g.texte(M, -2.0, 17.7, "ELT", 2.5, **dict(k, n=1.34)); g.texte(M, -14.3, .3, "EMERGENCY USE ONLY", 2.0, tourne=90, etroit=.93, **k)
    for y, t in ((9.0, "ON"), (1.2, "ARM/"), (-1.9, "OFF"), (-9.9, "TEST")): g.texte(M, -11.9, y, t, 1.7, align="gauche", etroit=.9, **k)
    for y, t in ((-15.3, "TO TEST:"), (-18.0, "PRESS TEST FOR"), (-20.7, "1 SECOND THEN"), (-23.4, "RELEASE")): g.texte(M, -.6, y + .5, t, 1.6, etroit=.86, **k)
    lignes = [dict(poly=[(-8.6 + .55 * i, -1.3 + .62 * i), (-3.6, -1.3 + .62 * i), (-3.6, -1.0 + .62 * i), (-8.3 + .55 * i, -1.0 + .62 * i)], couleur="blanc") for i in range(6)]; arcs = [dict(ligne=[(-9.8, -1.7), (-6, -2.3), (0, -2.55), (6, -2.3), (9.6, -1.6)], ep=.55, couleur="blanc"), dict(ligne=[(-4.6, -3.4), (-3.4, -2.4)], ep=.4, couleur="blanc")]; g.dessin(M, -.6, 23.0 - .4, lignes + arcs + [dict(texte="ARTEX", x=3.0, y=.4, h=2.9, style="large_italique", couleur="blanc")], n=1.26, nuit=False)
    # reperes du basculeur, sur ses deux pentes
    for y, t in ((4.6, "barre"), (0.0, "rond"), (-4.6, "deux")):
        pz = 1.0; u = {"barre": [dict(poly=[(-1.7, -.35), (1.7, -.35), (1.7, .35), (-1.7, .35)], couleur="blanc")], "rond": [dict(cercle=(0, 0, 1.45), ep=.55, couleur="blanc")], "deux": [dict(poly=[(-1.7, e - .3), (1.7, e - .3), (1.7, e + .3), (-1.7, e + .3)], couleur="blanc") for e in (-.75, .75)]}[t]
        zt, zm, y1 = 5.3, 3.4, 15.9 / 2 - 1.0 - .42; al = math.atan2(zt - zm, y1 - .45 - .9) * (1 if y > 0 else -1 if y < 0 else 0); z = zm + (0 if y == 0 else (abs(y) - .9) * (zt - zm) / (y1 - .45 - .9)); g.dessin(M @ tra(5.2, -.4 + y, 1.2 + z) @ rot("X", math.degrees(al)), 0, 0, u, noeud="SUP_022", n=.06 if y else .5, nuit=False)


def tout():
    tole_bombee(); fonds(); commandes(); barre(); garde("SUP_015", m_(*SUP[14])); balise()
