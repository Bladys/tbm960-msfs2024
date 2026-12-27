# -*- coding: utf-8 -*-
"""affine.py : formes basses plus rondes et cannelures en vraie forme (une seule fois ; copie d'avant dans travail/avant_2512)."""
import os
S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/"
def change(nom, L):
    t = open(S + nom, encoding="utf-8").read()
    for a, b in L:
        assert t.count(a) == 1, (nom, t.count(a), a[:90]); t = t.replace(a, b)
    compile(t, nom, "exec"); f = S + nom; open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f); print(nom, len(L), "changements")

change("familles.py", [
("PI = math.pi\n", '''PI = math.pi
# finesse des formes basses : moins de 0,045 mm d'ecart au vrai rond (la planche se regarde de tout pres) ; ne touche que ma zone, la bibliotheque n'est pas modifiee
_segs, _coussin = P.segs, P.coussin
def segs(r, ecart=.12, mini=8, pas=4): return _segs(r, min(ecart, .045), mini, pas)
def coussin(l, h, r, prof, k=4, *a, **q): return _coussin(l, h, r, prof, max(k, 4) if r > 1.0 else k, *a, **q)
P.segs, P.coussin = segs, coussin
'''),
("# ------------------------------------------------------------------ poussoirs carres (degivrage)", '''# ------------------------------------------------------------------ boutons canneles : la forme basse a ses vraies cannelures, une arete par creux et une par crete, en phase avec la forme haute
def cannele(prof, cotes, creux, lignes, fin="noir_satin", dessus=True):
    return tour(prof, cotes * 2, fin, dessus=dessus, a0=0, rayon=lambda t, i, r: r - creux * abs(math.cos(t * cotes / 2)) ** .8 if i in lignes else r)


def bouton_molete(d, h, jupe, cotes):
    f = P.bouton_molete(d, h, jupe, cotes, False); R = d / 2; b = cannele([(R + jupe, 0), (R + jupe, 1.05), (R, 1.75), (R * .97, h - 1.1), (R * .97 - .3, h - .3), (R * .97 - 1.0, h)], cotes, .32, (2, 3)); return Famille(("molete_vrai", d, h, jupe, cotes), {"MOBILE": b}, f.haut, None, f.mouv)


def _petit(r, h, z0, cotes, creux): return cannele([(r, z0), (r, z0 + 1.9), (r * .97, z0 + h - 1.1), (r * .97 - .3, z0 + h - .3), (r * .97 - 1.0, z0 + h)], cotes, creux, (1, 2))


def bouton_double(d1, h1, d2, h2, c1, c2):
    f = P.bouton_double(d1, h1, d2, h2, c1, c2); R, r = d1 / 2, d2 / 2; e = cannele([(R, .1), (R, .5), (R * .97, h1 - .9), (R * .97 - .25, h1 - .25), (R * .97 - .8, h1), (r - .4, h1)], c1, .30, (1, 2), dessus=False); return Famille(("double_vrai", d1, h1, d2, h2, c1, c2), {"EXT": e, "INT": _petit(r, h2, h1 + .25, c2, .28)}, f.haut, None, f.mouv)


def bouton_simple(d, h, cotes):
    f = P.bouton_simple(d, h, cotes); return Famille(("simple_vrai", d, h, cotes), {"MOBILE": _petit(d / 2, h, .1, cotes, .30)}, f.haut, None, f.mouv)


# ------------------------------------------------------------------ poussoirs carres (degivrage)'''),
('''n = 14; f = tour([(4.3, 0), (4.3, 1.5), (3.9, 1.9), (3.05, 1.9), (3.05, .4)], n, "noir_brillant", dessus=False); m = tour([(2.8, .2), (2.8, 3.3), (2.3, 4.2), (1.2, 4.7)], 12, "acier")''', '''n = 24; f = tour([(4.3, 0), (4.3, 1.5), (3.9, 1.9), (3.05, 1.9), (3.05, .4)], n, "noir_brillant", dessus=False); m = tour([(2.8, .2), (2.8, 3.1), (2.42, 3.9), (1.6, 4.45), (.7, 4.68)], 20, "acier")'''),
('''P._disque_uv(tour([(5.0, 5.02), (2.8, 5.57)], 16, "CKP_VOYANTS"))''', '''P._disque_uv(tour([(5.0, 5.02), (2.8, 5.57)], segs(6.0, .10), "CKP_VOYANTS"))'''),
('''f = [(7.8, 0), (7.8, 1.2), (7.3, 1.7), (6.75, h - .8), (6.1, h - .1), (5.6, h - .35)]; b = tour(f, n, "noir_satin", dessus=True); cot = 32''', '''cot = 32; b = cannele([(7.8, 0), (7.8, 1.15), (7.22, 1.85), (6.71, h - 1.3), (6.5, h - .4), (6.05, h - .1), (5.6, h - .38)], cot, .30, (2, 3))'''),
('''n = 12; pz = -1.0; f = puits(anneau(7.2, 15.2, 3.59, 6)''', '''n = 20; pz = -1.0; f = puits(anneau(7.2, 15.2, 3.59, 6)'''),
('''{"MOBILE": roue(32, 5) + bande(32, 3) + bras(2)}''', '''{"MOBILE": roue(48, 6) + bande(48, 3) + bras(3)}'''),
('''{"AMBRE": lampe(32, 3)}''', '''{"AMBRE": lampe(48, 3)}'''),
('''n = 32 if not haute else 128; pied = .2''', '''n = 48 if not haute else 144; pied = .2'''),
('''2 if not h else 8, "noir_satin")
        if h:''', '''3 if not h else 8, "noir_satin")
        if h:'''),
('''p = tour(dq, 28 if not h else 96, "noir_satin") + lame''', '''p = tour(dq, 40 if not h else 96, "noir_satin") + lame'''),
('''"MOBILE": tour(q(5, 4, .3), 24, "noir_brillant")''', '''"MOBILE": tour(q(5, 4, .3), 40, "noir_brillant")'''),
('''[cercle(0, 0, 9.75, 24 if not haut else 96)]''', '''[cercle(0, 0, 9.75, 36 if not haut else 96)]'''),
('''[cercle(0, 0, 2.8, 12 if not haut else 48)]''', '''[cercle(0, 0, 2.8, 16 if not haut else 48)]'''),
('''(4.7, h + .4)], 24, "plastique_gris")''', '''(4.7, h + .4)], 36, "plastique_gris")'''),
('''(4.0, h - 4.6)], 24, "fond_joint")''', '''(4.0, h - 4.6)], 36, "fond_joint")'''),
('''corps(2, False) + fd + tg(12)''', '''corps(2, False) + fd + tg(16)'''),
('''{"FIXE": f(24, False)}, {"FIXE": f(96, True)}''', '''{"FIXE": f(36, False)}, {"FIXE": f(96, True)}'''),
('''6 if not h else 16, "laiton"''', '''8 if not h else 16, "laiton"'''),
('''fx = embase(2, pr_b) + pat(2) + axe(10, False)''', '''fx = embase(2, pr_b) + pat(2) + axe(14, False)'''),
])
change("places.py", [
('''a("GAU_002", P.bouton_molete(14.6, 16.0, .7, 30, False)''', '''a("GAU_002", F.bouton_molete(14.6, 16.0, .7, 30)'''),
('''a("DRO_005", P.bouton_molete(14.6, 16.0, .7, 30, False)''', '''a("DRO_005", F.bouton_molete(14.6, 16.0, .7, 30)'''),
('''P.bouton_double(18.4, 8.0, 12.4, 8.0, 40, 28)''', '''F.bouton_double(18.4, 8.0, 12.4, 8.0, 40, 28)'''),
('''P.bouton_simple(11.4, 12.0, 28)''', '''F.bouton_simple(11.4, 12.0, 28)'''),
])
change("plan.py", [("def adouci(poly, R, pas=22.5):", "def adouci(poly, R, pas=11.25):"), ("def rect(u0, u1, v0, v1, r=5.0, pas=22.5):", "def rect(u0, u1, v0, v1, r=5.0, pas=11.25):")])
change("gtc.py", [
("kb, kc, ks, kt = (14, 3, 5, 8) if not haut", "kb, kc, ks, kt = (18, 5, 5, 8) if not haut"),
("4.0, 30 if not haut else 7.5), 32.0)", "4.0, 15 if not haut else 7.5), 32.0)"),
("24 if r > 9 else 18, \"cadre_garmin\"", "40 if r > 9 else 32, \"cadre_garmin\""),
])
change("structure.py", [
("k = 3 if not haut else 10; r = 4.0", "k = 5 if not haut else 10; r = 4.0"),
("m = 3 if not haut else 9; th = np.linspace(0, math.pi / 2, m)", "m = 4 if not haut else 9; th = np.linspace(0, math.pi / 2, m)"),
("pas = 9.0 if not haut else 3.0; casq", "pas = 5.0 if not haut else 2.5; casq"),
])
