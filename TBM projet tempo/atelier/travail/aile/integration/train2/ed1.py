# passe 2, points 1 a 5 : contours des portes, ouverture, joint, vis, bourrelets
import ch, sys, numpy as np
from remplace import fais
Z = np.load(ch.U + "contours.npz"); f = lambda C: "[" + ", ".join("(%s, %s)" % (("%.3f" % x).rstrip("0").rstrip("."), ("%.3f" % a).rstrip("0").rstrip(".")) for x, a in C) + "]"
import contours as K
CO = []
CO.append(("PORTE_JAMBE = [(50.45, -151.95)", "\nPUITS_ROUE", "PORTE_JAMBE = " + f(K.JAMBE) + "      # polygone : pieces_aile_puits arrondit ses coins [M] +-0,3 : D-FBNV, N850BN et photo Daher b (camera recalee sur la jambe seule) ; bord bas penche comme sur Sirocco et D-FBNV"))
CO.append(("PORTE_BASSE = [(37.0, -147.6)]", "\n# ouverture de la peau", "PORTE_BASSE = " + f(Z["CB"]) + "      # contour lisse, vrais arcs [M] +-0,3 : bord droit et levre remontes de .3 a 1.3 in vers la jambe : milieu entre les photos portes fermees (Sirocco, OE-EKZ, D-FBNV) et la photo Daher b ou elle est .45 plus haut sur la fourche ; epaulement et col arriere de D-FBNV et F-HAHF ; cercle de la poche ; la levre (x > 50,5) passe sous la porte de jambe"))
CO.append(("# ouverture de la peau : poche ronde + tranchee (contour de la porte de jambe agrandi de 3 mm) ; dans l'ordre : arc de la poche, dent, bord arriere, bout, bord avant\nJEU_PORTE = .12", "# ouverture de la peau : le tour des deux portes fermees, deja arrondi (8,5 degres par segment au plus ; petits coins : fleche sous .0035 in), decale de JEU_PORTE, et le cercle de la poche la ou la porte basse est coupee droit. Dans l'ordre : dent avant, cercle, epaulement et ligne du col, coin, tour de la porte de jambe. Refaire PORTE_JAMBE, PORTE_BASSE et cette liste ENSEMBLE (travail/aile/integration/train2/contours.py)\nJEU_PORTE = .08"))
CO.append(("OUVERTURE_TRAIN = _arc(9.96,", "\nPLAFOND_PUITS", "OUVERTURE_TRAIN = " + f(Z["O"])))
CO.append(("VIS_PORTE_BASSE = [(41.3, -158.5), (42.0, -153.2), (38.5, -158.2), (39.3, -152.9)]   # quatre paires de vis (deux a 20 mm), porte fermee", "VIS_PORTE_BASSE = [(41.85, -158.3), (42.75, -153.0), (39.0, -157.95), (40.05, -152.7)]   # milieux des quatre paires de vis (deux a 20 mm, en ligne avec le bord droit), porte fermee [M] D-FBNV et photo Daher b"))
PE = [("def bord_train():", "\n\ndef levre_spoiler", '''def bord_train():
    """bord plie de l'ouverture du train : anneau clair en retrait, un demi-millimetre vers l'interieur, replie aussi au-dessus de la peau (sans cela on en voyait le dos depuis le puits). Il suit point par point la decoupe, qui est deja le tour lisse des portes decale de JEU_PORTE : le trait autour des portes garde la meme largeur"""
    p = T.moulure(PEAU, ligne(G.OUVERTURE_TRAIN + G.OUVERTURE_TRAIN[:1], "b", 2.5)[:-1], [(.18, -.014), (-.025, -.014), (-.025, -.13), (-.005, -.13), (-.005, -.014)], "composite_blanc", boucle=False, bord=(3., 3.)); return [dict(p=p, nom="AILE_BORD_TRAIN", libelle="Bord plié de l'ouverture du train", ref="[M] D-FBNV", eclate=(0, -10, 0), atlas="W", ouvert=1)]
''')]
PU = []
# --- outils
PU.append(("    D = T.serre(C, .7, .7, ferme); Q = T.decale(D, -e, ferme); Q = Q[T.distance(Q, D, ferme) > e - .03]; return Q[np.r_[True, np.linalg.norm(np.diff(Q, axis=0), axis=1) > .25]]",
 "    D = T.serre(C, .7, .7, ferme); Q = T.decale(D, -e, ferme); return clairseme(Q[T.distance(Q, D, ferme) > e - .03], .22, ferme)"))
PU.append(("def anneau(C, e, ferme=True):", '''def clairseme(Q, d, ferme=True):
    """garde un point tous les d au moins : les arcs denses restent des arcs"""
    Q = np.asarray(Q, float); g = [0]
    for i in range(1, len(Q)):
        if np.linalg.norm(Q[i] - Q[g[-1]]) >= d: g.append(i)
    if ferme and len(g) > 3 and np.linalg.norm(Q[g[-1]] - Q[0]) < d: g.pop()
    return Q[g]


def anneau(C, e, ferme=True):'''))
# --- paroi de la poche : elle s'elargit avec l'epaulement de l'ouverture
PU.append(("def h_coupe(d): return np.interp(d, [281.5, 286.3, 312.0], [7.2, 4.4, .06])            # echancrure octogonale : hauteur du bord libre au-dessus de la peau [M] N850BN",
 '''D_FIN = 307.5; _OT = np.array([(np.degrees(np.arctan2(a - CA, x - CX)) % 360, np.hypot(x - CX, a - CA)) for x, a in G.OUVERTURE_TRAIN]); _OT = _OT[(_OT[:, 0] > 276) & (_OT[:, 0] < D_FIN + 3) & (_OT[:, 1] < 10.6)]; _OT = _OT[np.argsort(_OT[:, 0])]      # la paroi s'arrete a la dent arriere de l'ouverture
def r_mur(d): d = np.asarray(d, float); return np.where(d > 280, np.maximum(np.interp(d, _OT[:, 0], _OT[:, 1]) + .04, R_P), R_P)      # elle suit l'epaulement de l'ouverture : .2 in de plus que le cercle entre 284 et 307 degres
def h_coupe(d): return np.interp(d, [281.5, 286.3, D_FIN], [7.2, 4.4, .06])            # echancrure octogonale : hauteur du bord libre au-dessus de la peau [M] N850BN'''))
PU.append(("MUR = T.CarteFonction(lambda u, v: np.stack([CX + R_P * np.cos(u / R_P), yb(*sur_mur(u / R_P / RD)) + v, CA + R_P * np.sin(u / R_P)], 1),",
 "def _mur(u, v): d = np.asarray(u, float) / R_P / RD; x, a = sur_mur(d, r_mur(d % 360)); return np.stack([x, yb(x, a) + v, a], 1)\nMUR = T.CarteFonction(_mur,"))
PU.append(("    bas = lin(32, 312, 57); C =", "    bas = lin(32, D_FIN, 57); C ="))
PU.append(("(287.5, 3.70), (299, .95)): x, a = sur_mur(d, R_P); q = q + v.T(", "(287.5, 3.70), (299, .95)): x, a = sur_mur(d, float(r_mur(d))); q = q + v.T("))
# --- portes
PU.append(("def lisse_contour(C, R=2.0):", "\n\ndef _sur_peau", '''def lisse_contour(C, R, creux=.6, pas=8.5):
    """arrondit les coins du polygone releve (un rayon par coin saillant ; creux : rayon des coins rentrants) en vrais arcs de 8,5 degres par segment au plus (davantage seulement si la fleche reste sous .0035 in). OUVERTURE_TRAIN est calculee de la meme facon : le jeu autour des portes est constant"""
    P = np.asarray(C, float); n = len(P); R = np.broadcast_to(np.asarray(R, float), n); s = np.sign(T.aire(P)); Q = []
    for i in range(n):
        q, e0, e1 = P[i], P[i] - P[i - 1], P[(i + 1) % n] - P[i]; l0, l1 = np.linalg.norm(e0), np.linalg.norm(e1); e0, e1 = e0 / l0, e1 / l1; an = math.atan2(e0[0] * e1[1] - e0[1] * e1[0], e0 @ e1); r = R[i] if an * s > 0 else creux
        if abs(an) < 1.5 * RD: Q.append(q[None]); continue
        t = min(r * math.tan(abs(an) / 2), .46 * l0, .46 * l1); r = t / math.tan(abs(an) / 2); w = -r * np.sign(an) * np.array([-e0[1], e0[0]]); k = max(2, math.ceil(abs(an) / max(pas * RD, 2 * math.acos(1 - min(.0035 / r, .5))))); g = lin(0, an, k + 1); Q.append(q - e0 * t - w + np.stack([w[0] * np.cos(g) - w[1] * np.sin(g), w[0] * np.sin(g) + w[1] * np.cos(g)], 1))
    return np.concatenate(Q)
'''))
PU.append(("def contour_jambe(): n = len(G.PORTE_JAMBE)", "\n\ndef panneau(", '''def contour_jambe(): return _sur_peau(lisse_contour(G.PORTE_JAMBE, [.22] + [2.0] * (len(G.PORTE_JAMBE) - 2) + [.22]))      # [M] photo Daher c : coins du bas presque vifs, grands arrondis en haut
def contour_basse(): return _sur_peau(G.PORTE_BASSE)                                    # contour lisse des cotes : bord droit, cercle de la poche, epaulement et col arriere en biais [M] D-FBNV, F-HAHF
XH = max(p[0] for p in G.PORTE_BASSE)                                                  # levre haute de la porte basse : elle passe sous la porte de jambe, qui la recouvre de .7 a 1 in [M] photo Daher b (51,3) et D-FBNV (51,0)
def bas_jambe(a): b, h = G.PORTE_JAMBE[-1], G.PORTE_JAMBE[0]; return np.interp(a, [b[1], h[1]], [b[0], h[0]])      # bord bas de la porte de jambe fermee
RECUL = .10
def recul(P): return RECUL * G.lisse((-P[:, 0] - bas_jambe(G.PEAU.point(P)[:, 2]) + .19) / .045)      # marche de la levre, entre .19 et .145 in du bord de la porte de jambe [M] Sirocco : trait sombre de .24 in entre les deux portes
def _marche(e, n=9): a = lin(-164.14, -151.70, n); return np.asarray(G.uv(bas_jambe(a) - e, a, "b"), float)
'''))
PU.append(('''def panneau(nom, C, M, d0=-.05, carte=G.PEAU, **k): return bouge(T.tole(nom, carte, C, d0=d0, d1=0.0, maille=(3.6, 3.6),''', '''def panneau(nom, C, M, d0=-.05, carte=G.PEAU, m=3.6, **k): return bouge(T.tole(nom, carte, C, d0=d0, d1=0.0, maille=(m, m),'''))
PU.append(("def caisson(nom, bord, hauteur, plis, M, plateau, maille=3.6):", "def caisson(nom, bord, hauteur, plis, M, plateau, maille=3.6, lignes=()):"))
PU.append(("la rampe garde la trame du nid d'abeilles [M] photo Daher b\"\"\"", "la rampe garde la trame du nid d'abeilles [M] photo Daher b ; lignes : lignes du maillage dans la partie bombee\"\"\""))
PU.append(("fin=NID, dos=False, pliures=[mi(p) for p in plis]);", "fin=NID, dos=False, pliures=[mi(p) for p in plis], aretes=[mi(p) for p in lignes]);"))
PU.append(("_BANDE = G.pchip([0, .12, .35, .80, 1.42], [.045, .075, .29, .57, .80])                 # porte de jambe : bande en biseau, un peu bombee, le long du bord [M] photo Daher b : 1,35 in de large ; vue officielle",
 "_BANDE = G.pchip([0, .10, .25, .50, .80, 1.10, 1.42], [.045, .085, .235, .425, .585, .700, .80])      # porte de jambe : bourrelet bombe le long du bord, 45 degres dehors, 18 degres au pied du plateau ou il fait une arete [M] photo Daher b : 1,35 in de large ; vue officielle"))
PU.append(("def portes_jambe():", "\n\ndef _sans_haut", '''def portes_jambe():
    C = contour_jambe(); D = C.copy(); D[:, 0] = np.minimum(D[:, 0], -51.50); D = D[np.linalg.norm(D - np.roll(D, 1, 0), axis=1) > .05]      # vers le bas, la peau exterieure depasse le caisson d'un pouce
    h = lambda P: _BANDE(np.clip(T.distance(P, D), 0, 1.42)); boucle_ = lambda e: (lambda a: np.r_[a, a[:1]])(anneau(D, e)); return panneau("PORTE_JAMBE_PANNEAU", C, J_), caisson("PORTE_JAMBE_CAISSON", anneau(D, .08), h, [boucle_(1.42)], J_, lambda P: T.distance(P, D) > 1.36, 4.6, [boucle_(e) for e in (.25, .50, .80, 1.10)])
'''))
PU.append(("def portes_basse():", "\n\ndef p_joints", '''PAIRE = np.array([.2425, .9701]) * .39                                                # demi-ecart des vis d'une paire : 20 mm entre elles, en ligne avec le bord droit [M] D-FBNV
VIS_B = [G.uv(x + s * PAIRE[0], a + s * PAIRE[1], "b") for x, a in G.VIS_PORTE_BASSE for s in (-1, 1)]; VIS_B = np.array([np.ravel(q)[:2] for q in VIS_B], float)


def portes_basse():
    """panneau dont le haut est en retrait de .10 sous la levre de la porte de jambe, et caisson coupe droit en haut ; le maillage du panneau passe par ses vis, qui posent alors a plat"""
    C = contour_basse(); D, L, H = _sans_haut(C, XH - .04); L = T.serre(L, .7, .7, False); d = (VIS_B[1] - VIS_B[0]) / np.linalg.norm(VIS_B[1] - VIS_B[0])
    h = lambda P: np.maximum(np.minimum(_BANDE_B(np.clip(T.distance(P, L, False), 0, 1.28)), .19 + 12.0 * np.maximum(T.distance(P, H, False) - .055, 0)), .075 + recul(P)); bout = np.stack([np.full(9, -(XH - .13)), lin(H[:, 1].min(), H[:, 1].max(), 9)], 1)
    creuse = T.CarteFonction(lambda u, v: G.PEAU.point(np.stack([u, v], 1)) - recul(np.stack([u, v], 1))[:, None] * G.PEAU.normale(np.stack([u, v], 1)), lambda u, v: G.PEAU.normale(np.stack([u, v], 1)))      # les deux faces du panneau reculent ensemble
    def ligne(e): a = T.decale(L, -e, False); a = a[(T.distance(a, L, False) > e - .03) & (T.distance(a, H, False) > .25)]; return clairseme(a, .22, False)
    vis_ = [np.array([VIS_B[i] - d * .45, VIS_B[i], VIS_B[i + 1], VIS_B[i + 1] + d * .45]) for i in range(0, 8, 2)]
    return panneau("PORTE_BASSE_PANNEAU", C, B_, d0=-.088, aretes=[_marche(.19), _marche(.145)] + vis_, carte=creuse, m=2.4), caisson("PORTE_BASSE_CAISSON", anneau(D, .05), h, [ligne(.58), ligne(1.24), bout], B_, lambda P: (T.distance(P, L, False) > 1.18) | (T.distance(P, L, False) < .56), lignes=[ligne(.70), ligne(1.10)])
'''))
PU.append(('''    """filet noir en saillie sur le chant ; le haut''', "\n\n\nDOUBLEUR", '''    """filet noir en saillie sur le chant ; entre les deux portes, le trait sombre est au fond de la marche de la porte basse, .09 derriere sa face peinte, et seulement la ou la porte de jambe le cache train sorti (a > -162,1) : dehors, la couleur va jusqu'au bord de la levre [M] F-HAHF, D-FBNV ; Sirocco pour le trait"""
    P = [(-.012, -.008), (.016, -.021), (-.012, -.034)]; k = dict(ferme=False, boucle=False); C = contour_basse(); a = lin(-152.05, -162.1, 9)
    bande = T.moulure(G.PEAU, np.asarray(G.uv(bas_jambe(a), a, "b"), float), [(-.42, -.101), (-.42, -.090), (.143, -.090), (.143, -.101)], "joint_noir", bord=(1.9, 1.9), **k)
    return garde_sens(T.moulure(G.PEAU, contour_jambe(), P, "joint_noir", boucle=False, bord=(1.9, 1.9)).T(J_)), garde_sens((T.moulure(G.PEAU, _sans_haut(C, 50.0)[1], P, "joint_noir", bord=(1.9, 1.9), **k) + bande).T(B_))'''))
PU.append(('''    """quatre paires de vis a 20 mm sur la face exterieure de la porte basse [M] D-FBNV"""''', "\n\n\n# ====", '''    """quatre paires de vis a 20 mm sur la face exterieure de la porte basse, en ligne avec son bord droit [M] D-FBNV ; chacune sur la normale locale, un sommet du panneau sous son centre : elle depasse de .002 au bord a .008 au milieu"""
    v = T.vis_fraisee(.34, "visserie", "croix", n=16); return garde_sens(somme([v.T(m) for m in T.reperes(G.PEAU, VIS_B, .004, (-.2425, -.9701))]).T(B_))'''))
# --- ferrure, cale et joue remontees de .72 in sur la fourche, a la hauteur lue sur la photo Daher b
PU.append(("MF = biais((81.74, -44.98), (80.46, -41.30))", "MF = biais((81.70, -44.26), (80.42, -40.58))"))
PU.append(("JOUE = [(-158.26, -41.88), (-158.20, -42.50), (-157.84, -43.45), (-157.36, -44.30)]", "JOUE = [(-158.26, -41.16), (-158.20, -41.78), (-157.84, -42.73), (-157.36, -43.58)]"))
PU.append(("H = np.array([(79.50, -39.50, -158.18, .29), (79.50, -39.84, -158.34, .27), (79.66, -40.06, -158.60, .22), (80.18, -40.28, -158.66, .21), (80.42, -40.56, -158.64, .22), (80.49, -41.30, -158.52, .30)])",
 "H = np.array([(79.50, -39.45, -158.18, .29), (79.50, -39.68, -158.30, .27), (79.64, -39.85, -158.52, .23), (80.02, -39.98, -158.62, .22), (80.28, -40.16, -158.62, .23), (80.44, -40.60, -158.52, .30)])"))
PU.append(("for y in (-45.02, -42.4)]; C = [(-157.80, 3.12)", "for y in (-44.30, -41.68)]; C = [(-157.80, 3.12)"))
LOTS = {"cotes_aile.py": CO, "pieces_aile_peau.py": PE, "pieces_aile_puits.py": PU}
if __name__ == "__main__": fais(LOTS, essai="essai" in sys.argv)
