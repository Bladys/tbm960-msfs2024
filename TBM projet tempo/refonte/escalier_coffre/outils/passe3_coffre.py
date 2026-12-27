# -*- coding: utf-8 -*-
"""troisieme passe sur le coffre : feutre gris du vrai avion (planche T, grain repete), toles vues d'un seul cote, sangles, budget."""
import sys
F, ISS = sys.argv[1:3]; t = open(F, encoding="utf-8").read(); e = open(ISS, encoding="utf-8").read(); i = e.index("def issue_une_face("); une = e[i:e.index("\n\n\n", i)].replace("def issue_une_face(", "def une_face(")


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:150]); t = t.replace(a, b)


rem("""def soude(o, angle=30.0):""", une.replace("jette(o); ", "G.jette(o); ").replace(" / IN;", " / .0254;") + "\n\n\ndef soude(o, angle=30.0):")
# ------------------------------------------------ feutre
rem('''A_AV = F.A_PAREFEU - .20; Y_SOL,''', '''FEUTRE = dict(atlas="T", densite=.35, detail="MOQUETTE")                          # feutre gris chine, albedo .185 [M] LVY1, yt900 : teinte et ombre cuites sur T a petite finesse, fibres du grain repete. La moquette commune (planche M) est trois fois trop sombre et brune
D_CUIR = .5                                                                       # vinyle des housses : meme finesse que le cuir de l'issue de secours (un seul carreau de grain par planche)
A_AV = F.A_PAREFEU - .20; Y_SOL,''')
rem('''BOSSE = [(9.75, Y_SOL), (9.28, Y_SOL + .10), (8.98, Y_SOL + .50), (8.42, -9.75), (8.20, -8.92), (7.80, -8.40), (7.10, Y_BOSSE)]
''', '''

def _conge(a, b, c, t0, t1, n=6):
    """coin b arrondi entre les branches vers a et vers c, sur les longueurs t0 et t1."""
    a, b, c = (np.asarray(q, float) for q in (a, b, c)); p, q = b + (a - b) / np.linalg.norm(a - b) * t0, b + (c - b) / np.linalg.norm(c - b) * t1; return [tuple((1 - k) ** 2 * p + 2 * k * (1 - k) * b + k * k * q) for k in np.linspace(0, 1, n)]


BOSSE = _conge((14, Y_SOL), (9.12, Y_SOL), (8.22, Y_BOSSE), .60, .80) + _conge((9.12, Y_SOL), (8.22, Y_BOSSE), (0, Y_BOSSE), 1.25, 1.35)      # flanc de la bosse [M] LVY1, coins arrondis
''')
rem('''p = ouvre(p); p.m = ["moquette"] * len(p.f); p.angle = angle; return p''', '''p = ouvre(p); p.m = ["garniture_grise"] * len(p.f); p.angle = angle; return p''')
rem('''"""garniture de moquette repetee : la face vue seulement, cartes en pouces (planche M)."""''', '''"""garniture de feutre : la face vue seulement."""''')
rem('''"""Garnitures du coffre : feutre chine en matiere repetee, a maille assez serree pour porter l'ombre des coins ; le dos, contre la structure, n'est pas modelise."""''', '''"""Garnitures du coffre : feutre gris chine, une seule face ; le dos, contre la structure, n'est pas modelise."""''')
rem('''(2.7, 2.7)); p = Piece().ajoute(np.c_[P, np.full(len(P), A_AV)], [tuple(int(i) for i in q)[::-1] for q in tr], [[tuple(P[int(i)]) for i in q[::-1]] for q in tr], "moquette"); p.angle = 60.0''', '''(9.0, 9.0)); p = Piece().ajoute(np.c_[P, np.full(len(P), A_AV)], [tuple(int(i) for i in q)[::-1] for q in tr], [[tuple(P[int(i)]) for i in q[::-1]] for q in tr], "garniture_grise"); p.angle = 60.0; p.sens = True''')
t = t.replace('''atlas="M", ouvert=1))''', '''ouvert=1, **FEUTRE))'''); assert '"M"' not in t.replace('"RUM"', "")
rem('''(0, 0, 5), densite=.35, ouvert=1)''', '''(0, 0, 5), densite=.2, ouvert=1)'''); rem('''(0, 6, 0), densite=.35, ouvert=1)''', '''(0, 6, 0), densite=.2, ouvert=1)''')
rem('''t = g([0, .07, .18, .30, .42, .55, .66, .77, .88, 1]);''', '''t = g([0, .10, .24, .40, .56, .72, .86, 1]);''')
rem('''xs = [15.6, 12.7, 9.75, 8.98, 8.20, 7.10, 4.3, 1.4, -1.4, -4.3, -7.10, -8.20, -8.98, -9.75, -12.4, -15.0, -17.6, -20.08]''', '''xs = [15.6] + [x for x, _ in BOSSE[::2]] + [-x for x, _ in BOSSE[::-2]] + [-14.5, -20.08]''')
rem('''pr = [(x0, Y_SOL), (18.6, Y_SOL), (15.6, Y_SOL), (12.6, Y_SOL)] + BOSSE + [(3.6, Y_BOSSE), (0, Y_BOSSE), (-3.6, Y_BOSSE)] + [(-x, y) for x, y in BOSSE[::-1]] + [(-12.6, Y_SOL), (-16.2, Y_SOL), (X_DROITE - .08, Y_SOL)]''', '''pr = [(x0, Y_SOL)] + BOSSE + [(-x, y) for x, y in BOSSE[::-1]] + [(X_DROITE - .08, Y_SOL)]''')
rem('''d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([d[:, 1], -d[:, 0]], 1); n = n * np.where(n[:, 1:] < 0, -1, 1); r = q - .12 * n
    M = lambda c''', '''r = q - [0, .12]
    M = lambda c''')
rem('''for f in (0, .08, .24, .42, .60, .78, .92, 1)], 1)''', '''for f in (0, 1)], 1)''')
rem('''y = np.array([Y_SOL - .08, -10.5, -7.5, -4.5, -1.5, 1.5, 4.5, 7.2, 9.5, 11.2, 11.9, 12.5, 13.0, 13.3, Y_PLAFOND + .05]); f = np.array([0, .12, .26, .45, .62, .82, 1]);''', '''y = np.array([Y_SOL - .08, 4.5, 11.2, 12.3, 13.0, Y_PLAFOND + .05]); f = np.array([0, .3, .62, 1]);''')
# ------------------------------------------------ porte
rem('''d0=-F.EP_PEAU, d1=0, maille=(1.4, 3.4), biseau=.012, fin="fuselage_ext", fin_dos="cadre_porte_gris"), "SOUTE_PORTE_PEAU"''', '''d0=-F.EP_PEAU, d1=0, maille=(1.4, 3.4), biseau=.012, fin="fuselage_ext", dos=False), "SOUTE_PORTE_PEAU"''')
rem('''(14, 0, 0), atlas="D"))
    C = echantillon(CS, PAS_C, 2.2); W''', '''(14, 0, 0), atlas="D", ouvert=1))      # le dos de la tole est entierement couvert par la semelle du joint et le caisson
    C = echantillon(CS, PAS_C, 2.2); W''')
rem('''JOINT = [(-.09, -.064), (-.47, -.084)]''', '''JOINT = [(-.012, -.052), (-.47, -.084)]''')
rem('''(11, 0, 0), densite=.7))
    C = contour_gaches''', '''(11, 0, 0), densite=.7, ouvert=1))
    C = contour_gaches''')
rem('''    L.append(d_(T.tole("SOUTE_PORTE_DOUBLURE", KS, T.decale(echantillon(CS, PAS_C, 2.4), -.95), fentes(), d0=-1.045, d1=-.985, maille=(2.6, 3.6), biseau=.012, fin="primaire_vert", fin_dos="moquette", fin_chant="noir_mat", bord=(2.6, 3.6)), "SOUTE_PORTE_DOUBLURE"''', '''    L.append(d_(une_face(T.tole("SOUTE_PORTE_DOUBLURE", KS, T.decale(echantillon(CS, PAS_C, 2.4), -.95), fentes(), d0=-1.045, d1=-.985, maille=(2.6, 3.6), biseau=.012, fin="cuivre", fin_dos="moquette", bord=(2.6, 3.6), fin_chant="moquette")), "SOUTE_PORTE_DOUBLURE"''')
rem('''(5, 0, 0), densite=.6, detail="MOQUETTE"))''', '''(5, 0, 0), ouvert=1, **FEUTRE))''')
rem('''"[V] LVYd liseré ; [E] profondeur, boîtiers, lame", (9.5, 0, 0), densite=.7))''', '''"[V] LVYd liseré ; [E] profondeur, boîtiers, lame", (9.5, 0, 0), densite=.7, ouvert=1))''')
rem('''contact ; [E] trous de gâche, rôle du contact", (7, 0, 0)))''', '''contact ; [E] trous de gâche, rôle du contact", (7, 0, 0), densite=.8, ouvert=1))''')
# ------------------------------------------------ tablette : rivets en decalcomanie, densite
rem('''"[M] LVYd, LVY1 ; pas des trous mesuré par autocorrélation", (0, -4, 0), densite=.9, ouvert=1))''', '''"[M] LVYd, LVY1", (0, -4, 0), densite=.5, ouvert=1))''')
rem('''r = revolution([(0, 0), (0, .085), (.03, .075), (.055, .04), (.06, 0)], 8, "visserie", seuil=60); p += somme([r.T(repere((6.215, Y_TAB - .035, a), (0, -1, 0))) for a in np.r_[np.linspace(-78.5, -81.25, 4), np.linspace(-84.85, -88.75, 6)]]) + somme([''', '''p += somme([''')
rem('''    L.append(d_(p.T(INCL), "SOUTE_TABLETTE_BORDS", FU, "Bords pliés, raidisseurs et pattes de fixation de la tablette", "[M] LVYd, LVY1 ; [E] attaches arrière", (0, -4, 0), densite=.8))''', '''    L.append(d_(p.T(INCL), "SOUTE_TABLETTE_BORDS", FU, "Bords pliés, raidisseurs et pattes de fixation de la tablette", "[M] LVYd, LVY1 ; [E] attaches arrière", (0, -4, 0), densite=.7))
    q = lambda x, y, a: (INCL @ np.array([x, y, a, 1.0]))[:3]; r = [(q(6.215, Y_TAB - .043, a), (0, -1, 0)) for a in np.r_[np.linspace(-78.5, -81.25, 4), np.linspace(-84.85, -88.75, 6)]] + [(q(x, Y_TAB - .173, -82.75 + s * .30), (0, -1, 0)) for x in (12.2, 7.4, 2.6, -2.2, -7.0) for s in (-1, 1)]
    L.append(d_(tetes(r, .20, "rivets"), "SOUTE_TABLETTE_RIVETS", FU, "Rivets de la tablette", "[V] LVYd, ligne de points clairs ; [E] raidisseur", (0, -4.5, 0), atlas="U", ouvert=1))''')
rem('''[O] coffret au manuel ; [E] forme du coffret, nature des connecteurs", (0, 5, 0), densite=.7))''', '''[O] coffret au manuel ; [E] forme du coffret, nature des connecteurs", (0, 5, 0), densite=.45))''')
# ------------------------------------------------ sangles : largeur constante, trace pris sur la bosse
i = t.index("        x = np.r_[np.linspace(19.7, 10.2, 11),"); j = t.index("        xk = 15.65;", i)
t = t[:i] + '''        plat_ = lambda x: Y_SOL + .03 + .055 * (1 + np.sin(1.7 * x + ph)) * np.clip((19.9 - np.abs(x)) / 1.2, 0, 1) * np.clip((np.abs(x) - 9.75) / .6, 0, 1); b = np.array(BOSSE); w = np.gradient(b, axis=0); w /= np.linalg.norm(w, axis=1, keepdims=True); b = b + .03 * np.stack([w[:, 1], -w[:, 0]], 1); x = np.linspace(19.7, 10.4, 9); q = np.r_[np.c_[x, plat_(x)], b, b[::-1] * [-1, 1], [(-10.4, plat_(-10.4)), (-10.95, plat_(-10.95))]]; y = q[:, 1]; x = q[:, 0]
        bo = lambda sx, xa: [(xa + sx * (.10 + .15 * math.sin(math.radians(w))), Y_SOL + .24 + .145 * math.cos(math.radians(w))) for w in (-125, -85, -45, -5, 35, 75, 115, 150)]      # la sangle fait le tour de l'anneau et revient, cousue sur elle-meme
        q = np.r_[[(18.35, Y_SOL + .235), (19.2, Y_SOL + .225)], np.array(bo(1, 20.30)), [(20.05, Y_SOL + .055)], q, [(-11.12, Y_SOL + .055)], np.array(bo(-1, -11.32))[::-1], [(-10.6, Y_SOL + .225), (-9.95, Y_SOL + .235)]]; d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([d[:, 1], -d[:, 0]], 1); r = RB.ruban(np.c_[q, np.full(len(q), a)], np.c_[n, np.zeros(len(q))], "sangle_sombre", section=lg); z = r.v.reshape(-1, 4, 3); z[..., 2] = a + np.sign(z[..., 2] - a) * np.array([.5, .488, .488, .5]); s += r      # largeur vraie partout : RB.ruban elargit les coudes
''' + t[j:]
rem('''yk = float(np.interp(-xk, -x, y))''', '''yk = float(plat_(xk))''')
rem('''an = G.tore(0, .47, .075, 18, 6, "inox"); pl = bloc(rect(1.15, .92, .22, pas=30), -.02, .07, .02, "inox") + bloc(rect(.42, .30, .05, pas=60), .04, .22, .03, "inox")''', '''an = G.tore(0, .47, .075, 18, 6, "inox"); pl = bloc(rect(1.15, .92, .22, pas=45), .0, .07, .02, "inox") + bloc(rect(.42, .30, .05, pas=90), .04, .22, .03, "inox")''')
rem('''bloc(rect(1.62, 1.36, .12, pas=30), 0, .10, .03, "alu_brosse")''', '''bloc(rect(1.62, 1.36, .12, pas=45), 0, .10, .03, "alu_brosse")'''); rem('''bloc(rect(1.18, 1.00, .10, .13, 0, 30), .20, .31, .05, "noir_satin", bas=.03)''', '''bloc(rect(1.18, 1.00, .10, .13, 0, 45), .20, .31, .05, "noir_satin")''')
# ------------------------------------------------ barre : brides et bagues allegees ; housses en vinyle a grain
rem('''for x, r in ((12.2, .86), (1.6, .78)): s += revolution([(-.42, r - .02), (-.42, r + .08), (-.38, r + .11), (.38, r + .11), (.42, r + .08), (.42, r - .02)], 18,''', '''for x, r in ((12.2, .86), (1.6, .78)): s += revolution([(-.42, r - .02), (-.42, r + .07), (-.36, r + .11), (.36, r + .11), (.42, r + .07), (.42, r - .02)][1:5], 18,''') if False else None
rem('''(0, 6, 0), densite=.7)]''', '''(0, 6, 0), densite=D_CUIR, detail="CUIR")]''')
rem('''trace(P, 8.0, 4.0)''', '''trace(P, 8.0, 7.0)''')
# ------------------------------------------------ prise : ovale et capuchon ronds
rem('''def ovale(l, h, n=32)''', '''def ovale(l, h, n=44)''')
rem('''(1.18, .37), (1.18, 0)], 20, "nickel", seuil=30)''', '''(1.18, .37), (1.18, 0)], 24, "nickel", seuil=30)'''); rem('''(1.76, .27), (1.76, 0)], 20, "alu_poli_ext", seuil=30)''', '''(1.76, .27), (1.76, 0)], 28, "alu_poli_ext", seuil=30)''')
open(F, "w", encoding="utf-8", newline="\n").write(t); print("ok")
