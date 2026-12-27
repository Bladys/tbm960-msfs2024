exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/outils/ed1.py",encoding="utf-8").read().split("# ---- cotes")[0])
t,c=lit("pieces_train_verin.py")
t=rem(t,'''def contacts(): return _contact(PLAN_AR, .42, 1.04, .92 * D).T(MC_AR) + _contact(PLAN_AV, .27, 1.0, 2.86).T(MC_AV)
''','''# Gaine claire du contact avant (repere H, train sorti) : du raccord, une boucle au-dessus du corps puis le long du tube intermediaire. La boucle suit le petit tuyau beige qui se voit au-dessus de l'oeil dore
# sur la photo de face du 960 (28kemb, de (298, 514) a (193, 502) px) [P] ; le raccord du contact tombe juste dessous ; profondeur et suite du trajet [E]
GAINE_AV = [(-5.02, -18.60, -65.00), (-4.62, -18.48, -65.35), (-4.43, -18.24, -65.50), (-4.72, -17.98, -65.50), (-5.09, -17.77, -65.50), (-5.47, -17.76, -65.50), (-5.78, -17.83, -65.60), (-6.05, -18.00, -65.85), (-6.02, -18.13, -66.35),
            (-5.60, -18.08, -66.85), (-5.05, -18.15, -67.45), (-4.75, -18.10, -68.20), (-4.62, -17.82, -69.20), (-4.60, -17.52, -70.10), (-4.62, -17.36, -70.75)]


def contacts():
    p = _contact(PLAN_AR, .42, 1.04, .92 * D).T(MC_AR) + _contact(PLAN_AV, .27, 1.0, 2.86).T(MC_AV); m = pt(MC_AV, 2.98, 0, .30); P = souple([m] + [v_(q) for q in GAINE_AV], .45)
    b = repere(P[-1], P[-1] - P[-3]); return p + balaye(P, .095, 8, "tresse_claire") + (rond(-.30, .03, .135, 10, "caoutchouc_noir") + rond(.02, .30, .06, 8, "caoutchouc_noir")).T(b)
''')
t=rem(t,'''    Mx = MO @ repere((0, 0, 0), (0, 1, 0), (0, 0, 1)); return p.T(Mx) + revolution([(-1.93, 0), (-1.93, .46), (-1.62, .46), (-1.48, g - .02), (-1.30, g - .03), (-1.30, 0)], 24, OCRE).T(MO)
''','''    # graisseur au sommet de la couronne, cote paroi, et bout de fil a freiner brillant contre la face interieure, en haut : photo de face du 960 (28kemb, (121, 511) et (187, 578) px) [P] ; forme du graisseur normalisee [E]
    q = (six_pans(.20, .07, fin="visserie", z0=-.02) + revolution([(.04, 0), (.04, .075), (.10, .075), (.12, .045), (.145, .045), (.165, .062), (.195, .045), (.205, 0)], 8, "visserie", seuil=40)).T(MO @ repere((r - .01, .20, 0), (1, 0, 0), (0, 0, 1)))
    q = q + balaye([pt(MO, x, -g - d, z) for x, z, d in ((.60, .30, .012), (.74, .27, .030), (.86, .21, .034), (.97, .13, .030), (1.00, .03, .026), (.94, -.06, .030), (.84, -.10, .012))], .026, 5, "acier_nu")
    Mx = MO @ repere((0, 0, 0), (0, 1, 0), (0, 0, 1)); return p.T(Mx) + revolution([(-1.93, 0), (-1.93, .46), (-1.62, .46), (-1.48, g - .02), (-1.30, g - .03), (-1.30, 0)], 24, OCRE).T(MO) + q
''')
t=rem(t,'''d(contacts(), "VERIN_CONTACTS", C, "Contacts électriques qui signalent le vérin sorti ou rentré et verrouillé", "[O] ; place du contact arrière [E]"''','''d(contacts(), "VERIN_CONTACTS", C, "Contacts électriques qui signalent le vérin sorti ou rentré et verrouillé", "[O] ; boucle de la gaine avant [P] ; place du contact arrière et suite de la gaine [E]"''')
ecrit("pieces_train_verin.py",t,c); print("ok")
