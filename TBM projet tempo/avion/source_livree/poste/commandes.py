# -*- coding: utf-8 -*-
"""Les commandes du poste : noeuds, pivots, butees. Angles en degres, longueurs en pouces, repere H. 0 % = premiere position (en bas, a gauche ou vers l'avant).
[M] mesure sur le modele ou ses inscriptions, [D] manuel ou documentation, [E] estime."""
import numpy as np
from fabrique import *

I4 = np.eye(4); NOIR, CHROME, JAUNE, ROUGE, GRIS = ("TBM960_POSTE_" + c for c in ("NOIR", "CHROME", "JAUNE", "ROUGE", "GRIS")); ETQ = "TBM960_POSTE_ETIQUETTES"
MY = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])                 # profil (X, Z) local tendu vers -Y
rx = lambda M, d: autour(M, rot("X", d)); ry = lambda M, d: autour(M, rot("Y", d)); rz = lambda M, d: autour(M, rot("Z", d)); tz = lambda M, d: autour(M, tra(0, 0, d))


def lettres_on(h, e=.24):
    """« ON » en relief nul, centre, hauteur h (pouces), face vers +Z ; e : trait en fraction de h."""
    t = e * h; T = []; n = 20; l = .42 * h; X0 = -.52 * h
    for k in range(n):
        a, b = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n; p = lambda w, d: (X0 + (l - d) * np.cos(w), (.5 * h - d) * np.sin(w), 0); T += [(p(a, 0), p(b, 0), p(b, t)), (p(a, 0), p(b, t), p(a, t))]
    q = lambda *P: T.extend([(P[0], P[1], P[2]), (P[0], P[2], P[3])]); g, d, m = .12 * h, .90 * h, .5 * h
    q((g, -m, 0), (g + t, -m, 0), (g + t, m, 0), (g, m, 0)); q((d - t, -m, 0), (d, -m, 0), (d, m, 0), (d - t, m, 0)); q((g + t, m, 0), (g + t, m - 1.45 * t, 0), (d - t, -m, 0), (d - t, -m + 1.45 * t, 0)); return X._plat(T)


def plafond(s):
    # --- basculeurs : le haut enfonce = ON (dessine) ; OFF = 25 degres de l'autre cote ; jupe noire dessous, sans elle un jour s'ouvre sous le bord qui sort
    for nom, x in (("POSTE_PULSE", 8.72), ("POSTE_NAV", 8.08), ("POSTE_ECLATS", 7.44), ("POSTE_LUM_CABINE", 4.66), ("POSTE_LUM_ACCES", 4.02)):
        M = m_pla(x, 31.55, .05); s.noeud(nom, M[:3, 3], neuf=[(NOIR, place(m_pla(x, 31.55), boite(.452, .612, -.27, .045, dessous=False)), 0)]); s.anime(nom, nom, [(0, rx(M, 25)), (100, I4)])
    # --- poussoirs
    for nom, x, y in (("POSTE_TEST", 11.62, 31.45), ("POSTE_RESET_MAIN", 3.05, 32.10), ("POSTE_RESET_STBY", 2.42, 32.10), ("POSTE_ALLUMAGE", -3.42, 31.52), ("POSTE_FUEL_SEL", -5.21, 31.52), ("POSTE_SHIFT", -5.91, 31.52)):
        M = m_pla(x, y); s.noeud(nom, M[:3, 3]); s.anime(nom, nom, [(0, I4), (100, tz(M, -.055))])
    pastille = lambda x: place(m_pla(x, 31.52), cylindre(.112, .092, .112, 18, .008, bas=False))
    if s.q == 0:
        for nom, x, bleu, vert in (("POSTE_ALLUMAGE", -3.42, "AUTO", "ON"), ("POSTE_FUEL_SEL", -5.21, "AUTO", "MAN")):
            for l, m in ((bleu, "TBM960_POSTE_LAMPE_BLEUE"), (vert, "TBM960_POSTE_LAMPE_VERTE")): s.noeud("%s_%s" % (nom, l), m_pla(x, 31.52)[:3, 3], parent=nom, coupe=[], neuf=[(m, pastille(x), 0)])
    # --- rotacteur des phares : reperes OFF, TAXI, LDG vus du bouton a 231, 258 et 291 degres [M] ; rheostat PANEL : arc de 209 a 479 degres [M]
    M = m_pla(10.15, 31.52); s.noeud("POSTE_FEUX_EXT", M[:3, 3]); s.anime("POSTE_FEUX_EXT", "POSTE_FEUX_EXT", [(0, rz(M, -231)), (45, rz(M, -258)), (100, rz(M, -291))])
    M = m_pla(6.18, 31.55); s.noeud("POSTE_LUM_PANNEAU", M[:3, 3]); s.anime("POSTE_LUM_PANNEAU", "POSTE_LUM_PANNEAU", [(p, rz(M, -209 - 2.7 * p)) for p in range(0, 101, 10)])
    # --- leviers : dessines sur OFF, en bas
    for nom, x, y, d in (("POSTE_SOURCE", .93, 31.45, 28), ("POSTE_GENERATRICE", -.40, 31.45, 28), ("POSTE_AUX_BP", -4.46, 31.52, 25), ("POSTE_AP_TRIMS", -8.54, 31.45, 25), ("POSTE_DEMARREUR", -6.94, 31.52, 12)):
        M = m_pla(x, y, .05); s.noeud(nom, M[:3, 3]); s.anime(nom, nom, [(0, I4), (50, rx(M, -d)), (100, rx(M, -2 * d))])
    # --- ENGINE MODE : garde rouge en U, charniere en haut, levier court dessous (l'ancien bloc plein cachait le levier : remplace) [D] garde et deux positions, [E] formes
    G = m_pla(-2.74, 31.72); T = G @ tra(0, -.18, .06); s.remplace["POSTE_CAPOT_MOTEUR"] = s.compte_de("POSTE_CAPOT_MOTEUR") if s.q == 0 else 0
    U = [(.33, .03), (.33, .40), (.27, .46), (-.27, .46), (-.33, .40), (-.33, .03), (-.285, .03), (-.285, .385), (-.25, .415), (.25, .415), (.285, .385), (.285, .03)]
    garde = fusion(place(G @ MY, prisme(U, -.46, .51)), place(G @ MX, prisme([(.455, .03), (.53, .03), (.53, .30), (.455, .46)], -.33, .33)), place(G, boite(.42, .07, .405, .46, .01, cy=-.54)), place(G @ tra(0, .49, .06) @ MX, cylindre(.045, -.37, .37, 10)))
    P = G @ tra(0, .49, .06)
    if s.q == 0:
        s.fixes += [(NOIR, place(G, boite(.74, 1.14, -.01, .03, .012)), 0), (NOIR, place(G @ MX, prisme([(.40, 0), (.60, 0), (.60, .09), (.55, .13), (.44, .13), (.40, .09)], .34, .40)), 0), (NOIR, place(G @ MX, prisme([(.40, 0), (.60, 0), (.60, .09), (.55, .13), (.44, .13), (.40, .09)], -.40, -.34)), 0), (CHROME, place(G @ tra(0, -.18, 0), prisme(rond(.165, 6), .02, .115, .015)), 0), (NOIR, place(G @ tra(0, -.18, 0), cylindre(.105, .10, .13, 12, .01)), 0)]
        s.noeud("POSTE_CAPOT_MOTEUR", P[:3, 3], coupe=[], neuf=[(ROUGE, garde, 0)]); s.noeud("POSTE_MODE_MOTEUR", T[:3, 3], coupe=[], neuf=[(CHROME, place(T @ rot("X", 20), tige(0, .335, .05, .082, 14)), 0)]); s.anime("POSTE_MODE_MOTEUR", "POSTE_MODE_MOTEUR", [(0, I4), (100, rx(T, -40))])
    else: s.noeud("POSTE_CAPOT_MOTEUR", P[:3, 3])
    s.anime("POSTE_CAPOT_MOTEUR", "POSTE_CAPOT_MOTEUR", [(0, I4), (50, rx(P, -40)), (100, rx(P, -80))])
    # --- barre de coupure : cylindre raye tenu par deux bras noirs qui sortent des fentes ; en bas elle a pousse SOURCE et GENERATOR sur OFF [D] principe, photo 02a pour l'aspect, [M] fentes
    if s.q == 0:
        s.remplace["POSTE_BARRE_SECOURS"] = s.compte_de("POSTE_BARRE_SECOURS"); F = m_pla(.145, 31.4); B = F @ tra(0, .673, .55); L = []; bras = [(-.46, -.80), (-.28, -.80), (-.26, -.50), (.07, -.10), (.07, .09), (-.09, .12), (-.44, -.40)]
        for k in range(10): L.append((JAUNE if k % 2 == 0 else NOIR, place(B @ MX, tour([(.15, -1.62 + .324 * k), (.15, -1.62 + .324 * (k + 1))], 16)), 0))
        for z0, z1 in ((-1.70, -1.62), (1.62, 1.70)): L += [(NOIR, place(B @ MX, cylindre(.172, z0, z1, 16, .0)), 0), (NOIR, place(B @ MX, prisme(bras, z0, z1)), 0)]
        s.noeud("POSTE_BARRE_SECOURS", B[:3, 3], coupe=[], neuf=L); s.anime("POSTE_BARRE_SECOURS", "POSTE_BARRE_SECOURS", [(0, autour(F, tra(0, -.58, 0))), (100, I4)])


def bandeau(s, S):
    """voyant ambre du levier de train : bande claire sur la tranche du pommeau, du haut vers le bas en passant devant [D] repere 6 de la figure 7.5.1, photos 03e et 03f. Elle suit le pommeau reel, a 0,010 in au-dessus."""
    A, T = s.P["POSTE_TRAIN"]["CABINE"]; I = np.linalg.inv(S); v = A["POSITION"].astype(float) / PO @ I[:3, :3].T + I[:3, 3]; t = v[T]; t = t[t[:, :, 1].min(1) < -.4]; O = np.array([-.10, -1.09, 1.27]); w = np.radians(np.linspace(-118, 118, 27)); cx = (-.085, -.045, 0, .045, .085); P = np.empty((27, 7, 3))
    def perce(o, d):
        e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1); a = np.where(abs(a) < 1e-12, 1e-12, a); q = o - t[:, 0]; u = (q * h).sum(1) / a; k = np.cross(q, e1); b = k @ d / a; r = (e2 * k).sum(1) / a; return float(r[(u > -1e-6) & (b > -1e-6) & (u + b < 1 + 1e-6) & (r > 0)].max())
    for i, a in enumerate(w):
        d = np.array([0, np.sin(a), np.cos(a)]); r = [perce(O + (x, 0, 0), d) for x in cx]
        for j, x in enumerate(cx): P[i, 1 + j] = O + (x, 0, 0) + d * (r[j] + .012)
        P[i, 0], P[i, 6] = O + (cx[0], 0, 0) + d * (r[0] - .03), O + (cx[-1], 0, 0) + d * (r[-1] - .03)
    Q = []
    for i in range(26):
        for j in range(6): a, b, c, e = P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]; Q += [(a, b, c), (a, c, e)]
    F = X._plat(Q); g = F[0][F[2]].mean(1) - O; n = F[1][F[2][:, 0]]; assert ((g * n).sum(1) > -.02).all(), "bandeau retourne"; return place(S, F)


def planche(s):
    # --- alarmes : poussoirs lumineux ; voyants du train
    for nom, x, m in (("POSTE_ALARME", 14.72, "TBM960_POSTE_LAMPE_ROUGE"), ("POSTE_PRUDENCE", 13.46, "TBM960_POSTE_LAMPE_AMBRE")):
        M = m_pan(x, 18.69, -114.12); s.noeud(nom, M[:3, 3], autre=m, etiquette=ETQ); s.anime(nom, nom, [(0, I4), (100, tz(M, -.035))])
    for nom, x, y in (("POSTE_VERT_N", 9.18, 7.86), ("POSTE_VERT_L", 9.60, 7.46), ("POSTE_VERT_R", 8.77, 7.46)): s.noeud(nom, m_inc(x, y)[:3, 3], autre="TBM960_POSTE_LAMPE_VERTE")
    s.noeud("POSTE_GEAR_UNSAFE", m_inc(9.15, 6.99)[:3, 3], autre="TBM960_POSTE_LAMPE_ROUGE_CLAIRE"); s.noeud("POSTE_LETTRES_TRAIN", m_inc(9.18, 7.4)[:3, 3], etiquette=ETQ)
    for nom, y, x in (("POSTE_CHECK_DOWN", 6.26, 9.22), ("POSTE_LIGHT_TEST", 5.74, 9.20)): M = m_inc(x, y); s.noeud(nom, M[:3, 3]); s.anime(nom, nom, [(0, I4), (100, tz(M, -.05))])
    # --- levier de train : axe 3,46 in derriere la planche, 24 degres de DN (dessine) a UP ; tirer de 0,22 in pour quitter chaque butee [D] tirer puis bouger, [M] fente, [E] course
    S = m_inc(8.19, 7.12); C = S @ tra(0, 0, -3.46); d = S[:3, :3] @ np.array([0, -np.sin(np.radians(12)), np.cos(np.radians(12))]); tire = lambda p: tra(*(d * p)); pied = place(S @ tra(0, -.735, .07) @ rot("X", 12), cylindre(.048, -1.05, .12, 10, bas=False, haut=False))
    s.noeud("POSTE_TRAIN", C[:3, 3], neuf=[(CHROME, pied, 0)] + ([("TBM960_POSTE_LAMPE_TRAIN", bandeau(s, S), 0)] if s.q == 0 else [])); s.anime("POSTE_TRAIN", "POSTE_TRAIN", [(0, I4), (10, tire(.22)), (50, rx(C, -12) @ tire(.22)), (90, rx(C, -24) @ tire(.22)), (100, rx(C, -24))])
    # --- frein de parc : dessine sur ON (index a 3 h) ; relache : quart de tour, index a midi [D]
    M = m_inc(12.62, 5.20, .10); s.noeud("POSTE_FREIN_PARC", M[:3, 3]); s.anime("POSTE_FREIN_PARC", "POSTE_FREIN_PARC", [(0, rz(M, 90)), (50, rz(M, 45)), (100, I4)])


PY0 = H_PY(0, -119.5); GAZ_R, GAZ_Y0 = 7.6, .25                                       # manette : axe 7,5 in sous la platine, au milieu de la course gravee [E]
GAZ = {k: float(np.degrees(np.arctan((y - GAZ_Y0) / GAZ_R))) for k, y in (("REV", -1.74), ("IDLE", .77), ("MAX", 2.19), ("dessin", .43))}      # ordonnees des traits graves et de la lame dessinee [M]
GAZ_IDLE = 100 * (GAZ["IDLE"] - GAZ["REV"]) / (GAZ["MAX"] - GAZ["REV"])


def pylone(s):
    # --- manette des gaz et gachette d'inversion (barre en T sous l'avant du pommeau, figure 7.6.3)
    P = PY0 @ tra(.13, GAZ_Y0, .1 - GAZ_R); a = lambda k: rx(P, GAZ["dessin"] - GAZ[k]); A, B = PY0 @ np.array([.13, .72, 1.35, 1]), PY0 @ np.array([.36, .52, 2.5, 1]); s.noeud("POSTE_GAZ", P[:3, 3], neuf=[(NOIR, place(repere(A[:3], (B - A)[:3], (-1, 0, 0)), cylindre(.17, 0, float(np.linalg.norm(B - A)), 12, bas=False, haut=False)), 1)])      # col : sans lui un jour de 0,12 in se voyait entre la lame et le pommeau
    s.anime("POSTE_GAZ", "POSTE_GAZ", [(0, a("REV")), (GAZ_IDLE / 2, rx(P, GAZ["dessin"] - (GAZ["REV"] + GAZ["IDLE"]) / 2)), (GAZ_IDLE, a("IDLE")), (100, a("MAX"))])
    if s.q == 0:
        L = PY0 @ tra(.13, .4095, 0) @ rot("X", -11.65)                                # le long de la lame, penchee de 11,65 degres vers l'avant [M]
        barre = [(NOIR, place(L @ tra(0, .275, 1.30) @ MX, prisme([(-.07, -.075), (.05, -.075), (.08, -.04), (.08, .04), (.05, .075), (-.07, .075)], -.90, .90)), 0), (NOIR, place(L @ tra(0, .165, 0) @ MY, prisme([(-.13, .92), (.13, .92), (.24, 1.24), (.24, 1.34), (-.24, 1.34), (-.24, 1.24)], -.06, .0)), 0), (CHROME, place(L @ tra(0, .215, 0), cylindre(.045, 1.30, 1.52, 10)), 0)]
        s.noeud("POSTE_GACHETTE", (L @ tra(0, .275, 1.30))[:3, 3], parent="POSTE_GAZ", coupe=[], neuf=barre); s.anime("POSTE_GACHETTE", "POSTE_GACHETTE", [(0, I4), (100, autour(L, tra(0, 0, .16)))])
    # --- volets : axe 5 in sous la platine ; UP dessine, TO et LDG sur les traits graves ; petit ecart vers la gauche dans l'encoche de TO [M]
    P = PY0 @ tra(2.76, .478, -5); v = lambda aval, cote=0.: autour(P, rot("X", aval) @ rot("Y", -cote)); s.noeud("POSTE_VOLETS", P[:3, 3], neuf=[(NOIR, place(PY0 @ tra(2.76, -.217, -.05) @ rot("X", 8), cylindre(.075, -.75, .1, 10, bas=False, haut=False)), 0)]); s.anime("POSTE_VOLETS", "POSTE_VOLETS", [(0, I4), (42, v(5.6)), (50, v(5.77, 1.5)), (58, v(6.1)), (100, autour(P, rot("X", 12.1) @ tra(0, .10, 0)))])
    # --- selecteur de carburant : L dessine a 63 degres a gauche, R a 64 a droite, OFF en bas ; a tirer pour fermer [D]
    M = m_pan(-.05, -1.77, -123.05); f = lambda g, t=0.: autour(M, rot("Z", g) @ tra(0, 0, t)); s.noeud("POSTE_SELECTEUR", M[:3, 3], neuf=[(NOIR, place(M, cylindre(1.05, -.25, .2, 24, bas=False, haut=False)), 0)]); s.anime("POSTE_SELECTEUR", "POSTE_SELECTEUR", [(0, I4), (17, f(-42.3)), (33, f(-84.7)), (50, f(-127)), (55, f(-127, .15)), (75, f(-185, .15)), (95, f(-243, .15)), (100, f(-243))])
    # --- volant de compensateur : roue entiere (le segment dessine montrait sa corde en tournant : remplace au niveau 0) ; vers l'avant = piquer [D]
    C = np.array([3.24, 1.39, -117.43]); W = repere(C, (1, 0, 0), (0, 1, 0))               # Z local = axe de la roue, vers la gauche
    if s.q == 0:
        s.remplace["POSTE_COMP_PROFONDEUR"] = s.compte_de("POSTE_COMP_PROFONDEUR"); n = 60; cr = [((3.04 if k % 2 else 2.985) * np.cos(2 * np.pi * k / (2 * n)), (3.04 if k % 2 else 2.985) * np.sin(2 * np.pi * k / (2 * n))) for k in range(2 * n)]
        L = [(NOIR, place(W, prisme(cr, -.17, .17)), 0), (NOIR, place(W, cylindre(2.92, .17, .21, 60, .03, bas=False)), 0), (NOIR, place(W @ rot("X", 180), cylindre(2.92, .17, .21, 60, .03, bas=False)), 0)]
        for k in range(12):
            for R in (I4, rot("X", 180)): L.append((GRIS, place(W @ rot("Z", 30 * k) @ R @ tra(2.45, 0, 0), cylindre(.23, .205, .216, 14, .0, bas=False)), 0))
        s.noeud("POSTE_COMP_PROFONDEUR", C, coupe=[], neuf=L); s.anime("POSTE_COMP_PROFONDEUR", "POSTE_COMP_PROFONDEUR", [(p, autour(repere(C, (1, 0, 0), (0, 1, 0)), rot("Z", -3.6 * p))) for p in np.arange(0, 100.1, 12.5)])
    else: s.noeud("POSTE_COMP_PROFONDEUR", C)
    # --- compensateur d'ailerons : curseur a rappel, bascule de 6 degres de chaque cote [D] rappel, [E] angle
    A = H_PY(2.17, -121.42); s.noeud("POSTE_COMP_AILERONS", A[:3, 3], neuf=[(NOIR, place(A, boite(1.19, .22, -.16, .01, dessous=False)), 0)]); s.anime("POSTE_COMP_AILERONS", "POSTE_COMP_AILERONS", [(0, ry(A, -6)), (50, I4), (100, ry(A, 6))])
    # --- GND FEATHER : poussoir lumineux sous une garde ajouree, charniere en haut [D]
    if s.q == 0:
        A = H_AV(1.36, -115.80); s.noeud("POSTE_GND_FEATHER", A[:3, 3], ); s.noeud("POSTE_GND_FEATHER_ON", A[:3, 3], parent="POSTE_GND_FEATHER", coupe=[], neuf=[("TBM960_POSTE_LAMPE_AMBRE", place(A @ tra(0, 0, .2015), lettres_on(.20)), 0)]); s.anime("POSTE_GND_FEATHER", "POSTE_GND_FEATHER", [(0, I4), (100, tz(A, -.05))]); H = A @ tra(0, .50, .065)
        cadre = [(NOIR, place(A, boite(*b[:2], .20, .27, .012, cx=b[2], cy=b[3])), 0) for b in ((.98, .06, 0, -.49), (.06, .96, .46, 0), (.06, .96, -.46, 0))]
        s.noeud("POSTE_GND_FEATHER_GARDE", H[:3, 3], neuf=cadre); s.anime("POSTE_GND_FEATHER_GARDE", "POSTE_GND_FEATHER_GARDE", [(0, I4), (50, rx(H, -47)), (100, rx(H, -94))])


POUSSE, TIRE, ROULIS = 2.2, 5.2, 75                                                  # course des volants [E]


def volants(s):
    for c, k in (("G", 1), ("D", -1)):
        V = repere((k * 12.3, 8.60, -119.2), (0, .1806, -.9835), (-1, 0, 0)); E = repere((k * 12.45, 7.45, -112.9), (0, .1806, -.9835), (-1, 0, 0)); col, vol = "POSTE_COLONNE_VOLANT_" + c, "POSTE_VOLANT_" + c
        # le tube ne fait que coulisser ; il est prolonge derriere la planche, sinon son bout sortirait du collier manche tire
        if not s.noeud(col, V[:3, 3], neuf=[(NOIR, place(E, cylindre(.93, -5.7, .25, 20 if s.q == 0 else 10, bas=False, haut=False)), 1)]): s.noeud(col, V[:3, 3], coupe=[])
        s.anime("POSTE_VOLANT_TANGAGE", col, [(0, tz(V, -POUSSE)), (50, I4), (100, tz(V, TIRE))])
        s.noeud(vol, V[:3, 3], parent=col); s.anime("POSTE_VOLANT_ROULIS", vol, [(0, rz(V, ROULIS)), (25, rz(V, ROULIS / 2)), (50, I4), (75, rz(V, -ROULIS / 2)), (100, rz(V, -ROULIS))])
        if s.q == 0:                                                         # volant masquable : il cache le frein de parc a l'oeil du pilote [M] ; zone de clic invisible autour du collier, et fond noir du collier quand le tube n'y est plus
            s.noeud("POSTE_MASQUE_VOLANT_" + c, E[:3, 3], coupe=[], neuf=[("TBM960_POSTE_CLIC", place(E, cylindre(1.78, .15, 2.2, 14, bas=False)), 0)]); s.fixes.append((NOIR, place(m_inc(k * 12.45, 7.56, .03), tour([(1.0, 0), (0, 0)], 18)), 0))
            z = np.array((-.34 * k, .33, -.88))
            for nom, dz in (("POSTE_TRIM_VOLANT_" + c, .12), ("POSTE_DISC_VOLANT_" + c, 0)):
                X_ = s.P[nom]["CABINE"][0]["POSITION"].astype(float) / PO; N = repere((X_.min(0) + X_.max(0)) / 2 - dz * z, z, (-1, 0, 0))
                if "TRIM" in nom: cadre = "POSTE_CADRE_TRIM_" + c; s.noeud(cadre, N[:3, 3], parent=vol, coupe=[]); s.noeud(nom, N[:3, 3], parent=cadre); s.anime(nom + "_X", cadre, [(0, ry(N, -14)), (50, I4), (100, ry(N, 14))]); s.anime(nom + "_Y", nom, [(0, rx(N, 14)), (50, I4), (100, rx(N, -14))])      # un noeud par axe : deux animations ne se disputent pas la meme rotation
                else: s.noeud(nom, N[:3, 3], parent=vol); s.anime(nom, nom, [(0, I4), (100, tz(N, -.06))])


PALON, FREIN = 16, 15                                                                 # debattement des palonniers, inclinaison au freinage [E]


def palonniers(s):
    for c, x, k in (("GG", 16.4, 1), ("GD", 6.55, -1), ("DG", -6.55, 1), ("DD", -16.4, -1)):      # k = +1 : pedale gauche, en avant a 0 %
        H = repere((x, 3.0, -102.6), (0, 0, -1), (1, 0, 0)); B = repere((x, -4.2, -105.9), (0, 0, -1), (1, 0, 0)); av = lambda M, d: autour(M, rot("X", d))      # X local = gauche ; angle positif : le bas va vers l'avant
        R = lambda M, d: autour(repere(M[:3, 3], (0, 0, 1), (1, 0, 0)), rot("X", d))      # rotation autour de l'axe x de H : y vers a
        par = "POSTE_PALONNIER_" + c
        if not s.noeud(par, H[:3, 3], coupe=["POSTE_COLONNE_" + c]): s.noeud(par, H[:3, 3], coupe=[])
        s.anime("POSTE_PALONNIER", par, [(0, R(H, -PALON * k)), (50, I4), (100, R(H, PALON * k))])
        s.noeud("POSTE_PEDALE_" + c, B[:3, 3], parent=par); s.anime("POSTE_FREIN_G" if k > 0 else "POSTE_FREIN_D", "POSTE_PEDALE_" + c, [(0, I4), (100, R(B, FREIN))])


LEVE, GLISSE = 88, .12                                                                # pare-soleil releve : angle depuis la position dessinee, glissement vers la portiere ; plus haut, ou sans glisser, le film coupe le montant central [M]


def pare_soleil(s):
    for c, k in (("G", 1), ("D", -1)):
        A, B = np.array((k * 1.45, 29.44, -127.70)), np.array((k * 11.5, 29.10, -128.55)); u = (B - A) * k; u /= np.linalg.norm(u); M = repere(A, u, (0, -1, 0)); L = float(np.linalg.norm(B - A)); z0, z1 = (-.12, L + .05) if k > 0 else (-L - .05, .12)
        rail = place(M, prisme([(-.17, -.10), (-.10, -.17), (.38, -.13), (.42, -.09), (.42, .09), (.38, .13), (-.10, .17), (-.17, .10)], z0, z1)); s.noeud("POSTE_PARE_SOLEIL_" + c, A, neuf=[(NOIR, rail, 1)])
        r = lambda d: autour(M, tra(0, 0, k * GLISSE * d / LEVE) @ rot("Z", -d)); s.anime("POSTE_PARE_SOLEIL_" + c, "POSTE_PARE_SOLEIL_" + c, [(0, r(LEVE)), (33, r(LEVE * .67)), (67, r(LEVE * .33)), (100, I4)])


def ecrans(s):
    """vitres : exactement l'ouverture du cadre (y 10,375 a 16,825 pouces, demi-largeur 5,150), a 0,3 mm derriere sa levre [M] essai_2312/recul_ecran.py ; plus bas ou plus au fond, le bord du bas est cache (vu dans le jeu)"""
    for nom, x in (("TBM960_ECRAN_G", 12.8), ("TBM960_ECRAN_C", 0.), ("TBM960_ECRAN_D", -12.8)):
        if s.q > 2: continue
        l, h, y, a = 5.150, 3.225, 13.600, -113.248; v = np.array([(x + l, y + h, a), (x - l, y + h, a), (x + l, y - h, a), (x - l, y - h, a)]); F = (v, np.tile((0., 0., -1.), (4, 1)), np.array([(0, 2, 1), (1, 2, 3)]), np.array([(0., 0.), (1, 0), (0, 1), (1, 1)]))
        s.noeud(nom, (x, y, a), coupe=[], neuf=[(nom, F, 2)])


def collision(s):
    """PANEL_COLLISION : maillage invisible au niveau moyen de la planche, du pylone et du plafond [D] page Cockpit Collision Meshes ; un peu en retrait, pour que les commandes passent devant."""
    if s.q: return
    def carre(p, q, r, t): v = np.array([p, q, r, t], float); n = np.cross(v[1] - v[0], v[2] - v[0]); n /= np.linalg.norm(n); return v, np.tile(n, (4, 1)), np.array([(0, 1, 2), (0, 2, 3)])
    P, L, Q = m_pan(0, 13.5, -113.10), m_pla(.7, 31.4, -.06), []
    loc = lambda M, x0, x1, y0, y1: carre(*[(M @ np.array([x, y, 0, 1.]))[:3] for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]); inc = m_inc(0, 7.0, -.06); py = H_PY(0, -119.5, -.05); av = H_AV(0, -115.0, -.05)
    Q = [loc(P, -19, 19, -4.4, 5.8), loc(inc, -19, 19, -2.9, 2.4), loc(py, -3.5, 3.5, -3.1, 3.0), loc(av, -3.5, 3.5, -1.8, 1.9), loc(m_pan(0, -1.5, -122.95), -3.2, 3.2, -4, 3.2), loc(L, -12.3, 10.9, -1.3, 1.05)]
    s.noeud("PANEL_COLLISION", (0, 0, 0), coupe=[], neuf=[("TBM960_POSTE_COLLISION", fusion(*Q), 0)])


def construit(q):
    s = Poste(q); s.fixes = []; s.compte_de = lambda n: sum(len(T) for _, T in s.P.get(n, {}).values())
    for f in (plafond, planche, pylone, volants, palonniers, pare_soleil, ecrans, collision): f(s)
    if s.fixes: s.noeud("POSTE_FIXES", (0, 0, 0), coupe=[], neuf=s.fixes)
    while True:                                                              # noeuds vides sans enfant : retires
        par = {n["parent"] for n in s.N}; vide = {n["nom"] for n in s.N if not n["prims"] and n["nom"] not in par}
        if not vide: break
        s.N = [n for n in s.N if n["nom"] not in vide]; s.i = {n["nom"]: i for i, n in enumerate(s.N)}; s.A = {a: [c for c in L if c[0] not in vide] for a, L in s.A.items()}; s.A = {a: L for a, L in s.A.items() if L}
    return s


if __name__ == "__main__":
    for q in ([int(x) for x in sys.argv[1:]] or range(4)):
        s = construit(q); pris = sum(len(s.P[n][g][1]) for n, g in s.pris); tout = sum(len(T) for G in s.P.values() for _, T in G.values()); reste = {(n, g) for n, G in s.P.items() for g in G} - s.pris; rem = sum(s.remplace.values()); assert {n for n, g in reste} == {n for n, v in s.remplace.items() if v}, (reste, s.remplace); assert pris + rem == tout
        d = s.ecrit(os.path.join(SM, "TBM960_POSTE_LOD%d.gltf" % q)); n = sum(len(T) for x in s.N for *_, T in x["prims"]); v = sum(len(V) for x in s.N for _, V, *_ in x["prims"])
        print("niveau", q, ":", len(s.N) + 1, "noeuds,", sum(len(x["prims"]) for x in s.N), "primitives,", len(d.j.get("materials", [])), "matieres,", len(d.j.get("animations", [])), "animations,", n, "triangles =", pris, "repris +", sum(s.neufs.values()), "neufs ;", rem, "remplaces ; ecart au repos %.1e m ;" % s.ecart, v, "sommets ;", d.j["buffers"][0]["byteLength"], "octets")
