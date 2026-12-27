# -*- coding: utf-8 -*-
"""Modifications de pieces_alentour.py, pieces_moteur.py (trois extremites de cables) et decors.py : applique les remplacements a partir de src0."""
import re
L = lambda n: open(n, encoding="utf-8").read().rstrip("\n") + "\n\n\n"
S = open("src0/pieces_alentour.py", encoding="utf-8").read()


def rempl(a, b, n=1):
    global S
    if S.count(a) != n:
        raise SystemExit("motif trouve %d fois : %s" % (S.count(a), a[:90]))
    S = S.replace(a, b)


def bloc_(debut, fin, texte):
    global S
    i = S.index(debut); j = S.index(fin, i); S = S[:i] + texte + S[j:]


rempl("import cotes_moteur as K\n", "import cotes_moteur as K\nimport cotes_train as KT                             # volumes du train avant : pattes de la jambe, ouverture de la cloison\n")

# ------------------------------------------------------------------ plenum : le raccord inferieur s'ouvre vers l'avant sur le conduit
rempl("def plenum():\n", '''def _en_u(ext, inte, s0):
    """Anneau (contours exterieur et interieur) ampute de sa partie s < s0 : contour ferme en U."""
    def arc(C):
        C = [tuple(q) for q in C]; C = C if aire(C) > 0 else C[::-1]; n = len(C); i = next(i for i in range(n) if C[i - 1][1] <= s0 < C[i][1]); R = [C[(i + k) % n] for k in range(n) if C[(i + k) % n][1] > s0]; return [(R[0][0], s0)] + R + [(R[-1][0], s0)]
    return arc(ext) + arc(inte)[::-1]


def plenum():
''')
rempl("    p = p + extrusion(g, -13.9, -8.2, [h], f).T(Q) + extrusion(rect(15.6, 11.8, 1.1, 0, 47.1), -13.95, -13.82, [h], f).T(Q)\n", "    p = p + extrusion(_en_u(g, h, 42.0), -13.9, -8.2, fin=f).T(Q) + extrusion(_en_u(rect(15.20, 11.40, 1.0, 0, 47.1), rect(14.44, 10.64, .80, 0, 47.1), 42.42), -13.47, -13.34, fin=f).T(Q)\n")
rempl("p = p + somme([rivet(.11).T(repere(ps(x, -13.80, 47.1 + y), (0, 1, 0))) for x, y in [(sx * 7.5, y) for sx in (-1, 1) for y in np.linspace(-5, 5, 8)] + [(x, sy * 5.62) for sy in (-1, 1) for x in np.linspace(-6.4, 6.4, 8)]])", "p = p + somme([rivet(.11).T(repere(ps(x, -13.34, 47.1 + y), (0, 1, 0))) for x, y in [(sx * 7.42, y) for sx in (-1, 1) for y in np.linspace(-4.1, 4.7, 8)] + [(x, 5.52) for x in np.linspace(-6.4, 6.4, 8)]])")

# ------------------------------------------------------------------ caisson isole
rempl("def caisson():\n", L("caisson_nouveau.py") + "def caisson():\n")
rempl('''    Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_S], [0, 0, 0, 1.0]]); c = adouci([(13.3, -3.9), (22.3, -4.3), (21.2, -16.4), (12.9, -16.4)], [.8, .9, 1.0, .8])
    p = bloc(c, 49.0, 64.9, .45, "treillis", bas=.45).T(Q)
''', "    p = _corps_caisson()\n")

# ------------------------------------------------------------------ gaines et durites
rempl('''V(-11.95, -9.4, 53.9), V(-11.5, -9.9, 51.0), V(-11.5, -10.9, 46.0), V(-11.3, -11.8, 41.5), V(-8.4, -12.45, 38.4), V(0, -12.5, 38.0), V(8.4, -12.4, 38.0), V(12.7, -10.2, 38.4), V(13.6, -6.6, 39.2),''',
      '''V(-11.95, -9.4, 53.9), V(-11.5, -9.9, 51.0), V(-11.5, -10.9, 46.0), V(-11.6, -11.7, 41.6), V(-11.2, -12.1, 37.6), V(-9.5, -12.0, 34.9), V(-6.4, -11.66, 33.66), V(0, -11.60, 33.62), V(6.4, -11.66, 33.66), V(9.7, -11.7, 34.8), V(11.9, -10.7, 36.7), V(13.1, -8.9, 38.3), V(13.6, -6.6, 39.2),''')
rempl('''    for d in (12.0, 24.0, 33.0):
        a, t = au_long(P, d); n_ = n_ + ligature(a, t, .82, (0, 1, 0))
''', '''    for d in (12.0, 24.0, 33.0):
        a, t = au_long(P, d); n_ = n_ + ligature(a, t, .82, (0, 1, 0))
    for x in (-6.2, 6.2):                                                                                                  # colliers coussines : la gaine est tenue a l'arceau du bati
        i = int(np.argmin(np.linalg.norm(P - V(x, -11.66, 33.66), axis=1))); d = longueur(P)[i]; a, t = au_long(P, d + .01); n_ = n_ + collier(a, t, .80, (0, .62, -1), "gaine_noire", l=.7, lp=.62, ep=.12)
''')
rempl('''    q, _ = dur([np.array(pe(4.58, -8.8, 64.25)), V(4.4, -10.4, 64.0), V(4.8, -11.6, 62.6), V(6.2, -12.2, 60.8), V(7.0, -12.75, 59.7)], .52); r_ = r_ + q; q, _ = dur([V(2.2, -12.75, 59.6), V(2.1, -11.6, 60.4), V(.6, -10.0, 60.8), V(-.6, -8.6, 59.6)], .52); r_ = r_ + q
''', '''    (u1, _), (u2, _) = raccords_radiateur()                                                                                  # les deux tuyaux d'huile passent au-dessus des pattes de la jambe de train
    q, P1 = dur([np.array(pe(4.58, -8.8, 64.25)), V(4.45, -10.5, 63.9), V(5.3, -12.2, 62.6), V(7.4, -13.3, 60.6), V(9.7, -14.0, 58.0), V(11.2, -15.3, 55.6), V(12.35, -16.95, 53.7), u1], .52); r_ = r_ + q
    q, P2_ = dur([V(-.6, -8.6, 59.6), V(.6, -10.0, 60.8), V(2.1, -11.4, 60.4), V(3.8, -12.4, 59.6), V(6.6, -13.4, 57.7), V(9.2, -14.1, 55.6), V(11.1, -15.3, 53.5), V(12.35, -16.95, 52.0), u2], .52); r_ = r_ + q
    for X_ in (6.4, 9.6):                                                                                                   # colliers doubles entre les deux tuyaux
        (a, t1), (b, t2) = (au_long(X, float(np.interp(X_, np.maximum.accumulate(X[:, 0]), longueur(X)))) for X in (P1, P2_)); e_ = float(np.linalg.norm(b - a)) / 2 - .58
        n_ = n_ + collier(a, t1, .52, b - a, "gaine_noire", l=.5, lp=max(.30, e_), ep=.10, vis=False) + collier(b, t2, .52, a - b, "gaine_noire", l=.5, lp=max(.30, e_), ep=.10, vis=False) + ecrou(.19, tige_=.12).T(repere((a + b) / 2, np.cross(t1, b - a)))
''')
rempl('''    g = g + annelee([V(17.9, -18.9, 48.5), V(17.5, -18.9, 49.8), V(15.6, -18.6, 52.2), V(12.6, -17.9, 54.4), V(10.6, -17.2, 55.0), V(9.35, -17.0, 55.0)], 1.18, .42, .12, 16, "tuyau_annele", .6)
    g = g + bloc(rect(1.95, 2.3, .25), 0, 1.4, .15, "composite_noir").T(repere(V(18.2, -18.85, 48.4), (0, 0, 1))) + _embase(V(17.95, -18.9, 48.4), (0, 0, -1), 1.18, "alu_brut")
''', "")
rempl("# gaine annelee basse : ventilation du caisson ; gaine de l'entree NACA gauche vers le radiateur d'huile", "# gaine annelee basse : ventilation du caisson")

# ------------------------------------------------------------------ radiateur d'huile, condenseur
bloc_("def radiateur_huile():", "def climatisation_droite():", L("radiateur_nouveau.py"))
rempl('"""Condenseur de climatisation, soufflante et conduite depuis l\'entree NACA droite (implantation estimee)."""', '"""Condenseur de climatisation, sa grille et sa soufflante (implantation estimee)."""')
i = S.index("    # diffuseur : de l'entree NACA droite a la face avant du condenseur"); j = S.index("    for x, y in ((-14.0, -16.6), (-19.6, -16.6)):", i); S = S[:i] + "    p = p + grille_condenseur()\n" + S[j:]

# ------------------------------------------------------------------ conduit d'admission et separateur
i = S.index("# conduit derriere la couronne : station, hauteur du centre"); j = S.index("def tuyere():"); C = L("conduit_nouveau.py"); k = C.index("def conduit_admission():"); S = S[:i] + C[:k] + S[j:]
i = S.index("def conduit_admission():"); j = S.index("# ================================================================== cloison pare-feu"); S = S[:i] + C[k:] + S[j:]

# ------------------------------------------------------------------ cloison pare-feu
bloc_("def cloison_pare_feu():", "def longeron():", L("cloison_nouvelle.py"))
open("src/pieces_alentour.py", "w", encoding="utf-8", newline="\n").write(S); print("pieces_alentour.py ecrit", len(S))

# ------------------------------------------------------------------ trois cables du moteur : nouveaux passages dans la cloison, a l'exterieur de l'ouverture du train
S = open("src0/pieces_moteur.py", encoding="utf-8").read()
rempl("P(236, 12.3, 60.0), P(246, 12.5, 66.0), P(250, 12.8, 71.5)], .17, (.45, .62, .78)", "P(224.6, 12.15, 60.0), P(224.2, 12.16, 66.0), P(224.2, 12.15, 71.5)], .17, (.4595, .63, .7813)")
rempl("P(-52, 12.3, 60.0), P(-62, 12.5, 66.0), P(-69, 12.6, 71.5)], .175, (.50, .66, .82)", "P(-41.5, 12.3, 60.0), P(-39.2, 12.65, 66.0), P(-38.7, 12.8, 71.5)], .175, (.509, .6694, .8174)")
rempl("P(-55.5, 12.35, 60.0), P(-64.5, 12.55, 66.0), P(-71, 12.7, 71.5)], .175, (.13, .55, .75)", "P(-45.6, 12.05, 60.0), P(-44.8, 12.03, 66.0), P(-44.7, 12.02, 71.5)], .175, (.1315, .5561, .7579)")
open("src/pieces_moteur.py", "w", encoding="utf-8", newline="\n").write(S); print("pieces_moteur.py ecrit", len(S))

# ------------------------------------------------------------------ etiquettes portees par les deux boitiers remontes derriere la cloison
S = open("src0/decors.py", encoding="utf-8").read()
rempl("o=e_(0, -10.0, 81.1)", "o=e_(0, -5.7, 81.1)"); rempl("o=e_(3.2, -13.2, 78.2)", "o=e_(10.2, -5.3, 78.2)")
open("src/decors.py", "w", encoding="utf-8", newline="\n").write(S); print("decors.py ecrit", len(S))
