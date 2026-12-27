# -*- coding: utf-8 -*-
"""Refait la jante dans pieces_train_roue.py : remplace ou s'arrete."""
import os, py_compile, sys
f = os.path.join(sys.argv[1], "pieces_train_roue.py"); s = open(f, encoding="utf8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
r('''[D] eclate du fabricant ; [O] cotes du pneu et de la jante, cotes_train.py."""''', '''[D] eclate du fabricant ; [O] cotes du pneu et de la jante, cotes_train.py.
Refonte du 25/12/2026, sur l'image 1088 s du film d'un 960 redressee avec sa camera (train_avant/outils/redresse_1088.py) : le voile est un anneau de 2,02 de rayon borde d'une gorge sombre et
profonde, en haricots coupes par les trois bossages ; chaque tete de boulon est au fond d'un bossage creux ; couronne claire, creux trois fois plus sombre, levre lustree ; lettres plus petites."""''')
r('''R_FENTE = 2.335                                             # rayon du fut a la fente [C] ; 110 a 113 mm sur l'eclate [D]
''', '''R_FENTE = 2.335                                             # rayon du fut a la fente [C] ; 110 a 113 mm sur l'eclate [D]
CLAIR, LEVRE_FIN, CREUX, FOND, LETTRES = "jante_argent", "jante_levre", "jante_creux", "jante_fond", "jante_lettres"        # couronne, levre lustree, creux, fond des haricots, lettres
R_PIED = 2.172                                              # pied de la paroi, au niveau du voile
HARICOT = (2.020, 2.160, .50, 12.0)                         # gorge : rayon interieur [V], exterieur, cote |X| du fond [E], demi-ouverture laissee a chaque bossage (degres)
''')
r('''GORGE = [((S_VOILE, 2.02), 48), ((1.068, 2.128), 48), ((1.185, 2.18), 48), ((1.858, 2.262), 48), ((1.918, 2.335), 48)]                                                            # conge du voile, paroi en depouille, epaulement [C]
LEVRE = [((2.135, 2.94), 96), ((2.18, 3.02), 96), ((K.JANTE["demi_largeur"], 3.14), 96), ((2.15, 3.217), 96), ((2.085, K.JANTE["r_rebord"]), 96)]                            # bord du cone, levre arrondie [C] [P]''',
'''GORGE = [((S_VOILE, R_PIED), 48), ((1.845, 2.256), 48), ((1.892, 2.284), 48), ((1.918, 2.335), 48)]                                                            # paroi en depouille, epaulement arrondi [C]
LEVRE = [((2.131, 2.93), 96), ((2.176, 2.985), 96), ((K.JANTE["demi_largeur"] + .004, 3.03), 96), ((K.JANTE["demi_largeur"], 3.14), 96), ((2.15, 3.217), 96), ((2.085, K.JANTE["r_rebord"]), 96)]                            # bord du cone, ressaut, levre arrondie [C] [P] [V]''')
r('''    TB = [c * t for t in T_BOULONS]; TV = c * T_VALVE if c < 0 else c * T_BOULONS[0] + 180; f = "jante_argent"; po = c * X_PORTEE - (JEU / 2 if c < 0 else -JEU / 2); fe = c * X_FENTE
    p = tournee([q for q, _ in MOYEU], [n for _, n in MOYEU], ["alu_brut"] * 2 + [f] * (len(MOYEU) - 3), seuil=50)''', '''    TB = [c * t for t in T_BOULONS]; TV = c * T_VALVE if c < 0 else c * T_BOULONS[0] + 180; f = CLAIR; po = c * X_PORTEE - (JEU / 2 if c < 0 else -JEU / 2); fe = c * X_FENTE
    p = tournee([q for q, _ in MOYEU], [n for _, n in MOYEU], ["alu_brut"] * 2 + [f] * 4 + [CREUX] * (len(MOYEU) - 7), seuil=50)''')
r('''    p = p + tournee([q for q, _ in Q], [n for _, n in Q], [f] * (len(FUT)) + ["mastic_creme"] * (len(bas) - 1), seuil=50, dec0=20000, saute=((i_f, j_v),) if trou else ())
    vis = [boucle(.133, 10, *polaire(R_BOULON, t)) for t in TB]; web = [boucle(FUT[0][0][1], 48), boucle(MOYEU[-1][0][1], 48)] + vis
''', '''    g = len(GORGE); p = p + tournee([q for q, _ in Q], [n for _, n in Q], [CREUX] * (g - 2) + [f] * 2 + [LEVRE_FIN] * (len(LEVRE) - 1) + [f] * (len(FUT) - g - len(LEVRE) + 1) + ["mastic_creme"] * (len(bas) - 1), seuil=50, dec0=20000, saute=((i_f, j_v),) if trou else ())
    vis = [boucle(.133, 10, *polaire(R_BOULON, t)) for t in TB]; H_ = haricots(TB + ([TV] if c < 0 else [])); web = [boucle(FUT[0][0][1], 48), boucle(MOYEU[-1][0][1], 48)] + vis + H_; zh = HARICOT[2]
    for k, h in enumerate(H_): e = [tuple(np.array(q) * (1 + .010 * np.sign(HARICOT[0] + .07 - math.hypot(*q)) / math.hypot(*q))) for q in h]; p = p + paroi(e, zh, h, S_VOILE, FOND, 47000 + 40 * k) + plan([e], zh, FOND, 47500 + 40 * k)      # parois un peu evasees
    for k, t in enumerate(TB): p = p + revolution([(S_VOILE - .004, .338), (S_VOILE + .095, .326), (S_VOILE + .118, .306), (S_VOILE + .118, .284), (S_VOILE + .100, .266), (S_VOILE - .004, .259)], 18, CLAIR, seuil=50).T(tra(*polaire(R_BOULON, t), 0))      # bossage creux ou se loge la tete [V]
''')
r('''    p = p + plan(web, S_VOILE, f, 40000); T4''', '''    p = p + plan(web, S_VOILE, CREUX, 40000); T4''')
r('''def demi_jante(c):''', '''def haricots(T, nb=14):
    """Contours des gorges en haricot, entre deux bossages voisins des angles T ; sens direct."""
    r0, r1, _, d = HARICOT; T = sorted(t % 360 for t in T); L = []; b = (r1 - r0) / 2; m = (r0 + r1) / 2
    for k, t in enumerate(T):
        s = T[(k + 1) % len(T)] + (360 if k == len(T) - 1 else 0); a0, a1 = t + d, s - d; n = max(3, round((a1 - a0) / 96 * nb)); A = np.linspace(a0, a1, n + 1); q = [polaire(r1, a) for a in A]
        q += [tuple(np.array(polaire(m, a1)) + b * (math.cos(x * RAD) * np.array(polaire(1, a1)) + math.sin(x * RAD) * np.array(polaire(1, a1 + 90)))) for x in (45, 90, 135)] + [polaire(r0, a) for a in A[::-1]]
        q += [tuple(np.array(polaire(m, a0)) - b * (-math.cos(x * RAD) * np.array(polaire(1, a0)) + math.sin(x * RAD) * np.array(polaire(1, a0 + 90)))) for x in (135, 90, 45)]; L.append(q)
    return L


def demi_jante(c):''')
r('''    a = {1: -28.0, -1: 148.0}[c]; R = Relief(CONE, "jante_argent"); W = Relief(VOILE, "jante_argent"); R.traits("WARNING", .185, 2.625, a - 41.3, a - 10.4, .031, .027, 1.35)''',
  '''    a = {1: -28.0, -1: 148.0}[c]; R = Relief(CONE, LETTRES); W = Relief(VOILE, LETTRES); R.traits("WARNING", .135, 2.660, a - 39.0, a - 12.0, .021, .018, 1.35)      # hauteurs ramenees a celles du film [V]''')
r('''        R.traits(x, .135, r, a + p0, a + p1, .020, .022, 1.35)''', '''        R.traits(x, .108, r + .012, a + p0, a + p1, .0155, .017, 1.35)''')
r('''W.traits(x, .145, r, a + p0, a + p1, .020, .021, 1.3)''', '''W.traits(x, .115, r, a + p0, a + p1, .016, .017, 1.3)''')
open(f + ".neuf", "w", encoding="utf8", newline="\n").write(s); py_compile.compile(f + ".neuf", cfile=f + ".pyc_", doraise=True); os.remove(f + ".pyc_"); os.replace(f + ".neuf", f); print("fait")
