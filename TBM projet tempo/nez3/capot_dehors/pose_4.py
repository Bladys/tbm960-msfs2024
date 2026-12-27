# constat 9 : etiquette et symbole de la prise de parc, encre seule ; platine lissee ; tole du col a fleur
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/capot_dehors/src/"
def lit(n): t=open(D+n,encoding="utf-8",newline="").read(); return t.replace("\r\n","\n"),("\r\n" if "\r\n" in t else "\n")
def ecrit(n,t,nl): open(D+n,"w",encoding="utf-8",newline="").write(t.replace("\n",nl))
def rem(t,a,b,k=1): assert t.count(a)==k,(t.count(a),a[:90]); return t.replace(a,b)
t,nl=lit("decors.py")
t=rem(t,'    dict(nom="placard_externe", sur="CAPOT_INF", o=None, s=65.45, u=None, y=-16.95, l=4.25, h=1.40, rug=.30, met=.0),\n','''    dict(nom="placard_externe", sur="CAPOT_INF", o=None, s=65.86, u=None, y=-17.00, l=4.40, h=1.61, rug=.30, met=.0),      # [P] place et taille relevees sur N330KT ; encre seule, voir ENCRES dans peindre_moteur.py
    dict(nom="symbole_parc", sur="VIROLE_AR", o=None, s=70.73, u=None, y=-20.90, l=2.20, h=2.20, rug=.30, met=.0),         # [P] N330KT, F-HAHF
''')
a=t.index('    def placard_externe(d):'); b=t.index('    def plaque_vanne(d):')
t=t[:a]+'''    def placard_externe(d):
        """Placard officiel de la prise de parc (manuel, section 2.9, n° 17) : encre blanche sans fond, la peinture du capot se voit autour. [P] N330KT : cadre a coins vifs de 4,32 x 1,53 in, largeurs des cinq lignes mesurees."""
        im = toile(d, (0, 0, 0, 255)); dr = ImageDraw.Draw(im); q = PPP * E; m = .04; dr.rectangle((m * q, m * q, (d["l"] - m) * q, (d["h"] - m) * q), outline=blanc, width=round(.036 * q)); po = f(B, .222)
        for i, (t, l) in enumerate((("EXTERNAL  POWER", 2.40), ("28  VOLTS  D.C.  NOMINAL", 2.90), ("800  AMPS", 1.26), ("STARTING  CAPACITY  MIN", 3.09), ("DO  NOT  EXCEED  1000  AMPS", 3.50))):
            b = po.getbbox(t); g = Image.new("L", (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(g).text((-b[0], -b[1]), t, font=po, fill=255); g = g.resize((round(l * q), g.height), Image.LANCZOS)
            im.paste(blanc, (round((d["l"] - l) / 2 * q), round((m + .235 + .27 * i) * q - g.height / 2)), g)
        return im

    def symbole_parc(d):
        """Symbole dore derriere la prise de parc, en forme de fiche a deux broches : contour releve sur N330KT [P], a 0,1 in pres ; encre sans fond."""
        im = toile(d, (0, 0, 0, 255)); q = PPP * E; P = [(-.34, -1.02), (.69, -.80), (.61, .16), (1.03, 1.01), (.59, .91), (.20, .07), (0, .03), (-.44, .56), (-.79, .77), (-1.02, .60), (-.46, -.13)]
        ImageDraw.Draw(im).polygon([((d["l"] / 2 + x) * q, (d["h"] / 2 + y) * q) for x, y in P], fill=(176, 140, 52, 255)); return im

'''+t[b:]
t=rem(t,'placard_externe=placard_externe,','placard_externe=placard_externe, symbole_parc=symbole_parc,')
ecrit("decors.py",t,nl)
t,nl=lit("peindre_moteur.py")
t=rem(t,'''def peint_capot():
''','''ENCRES = {"placard_externe": (.871, .871, .840), "symbole_parc": (.434, .262, .034)}                              # etiquettes sans fond posees sur le capot : couleur de l'encre (lineaire) ; decors.py les dessine sur du noir


def peint_capot():
''')
t=rem(t,'''    peau = est("capot_ext")
''','''    peau = est("capot_ext"); encres = [(est("decor_" + k), np.array(v, np.float32)) for k, v in ENCRES.items() if "decor_" + k in ordre]; encres = [(m, v, np.clip(srgb(c[m]).max(1) / srgb(np.array(v)).max(), 0, 1)[:, None]) for m, v in encres]; sans_fond = np.any([m for m, _, _ in encres], axis=0) if encres else np.zeros_like(peau)
''')
t=rem(t,'nor[peau | e | est("echappement_int")] = (.5, .5, 1); ao = np.where(peau, np.minimum(ao / .9, 1), ao);','nor[peau | sans_fond | e | est("echappement_int")] = (.5, .5, 1); ao = np.where(peau | sans_fond, np.minimum(ao / .9, 1), ao);')
t=rem(t,'''    def sort(couches, dossier, avec_normale):
''','''    def sort(couches, dossier, avec_normale, clair=False):
''')
t=rem(t,'''oo[..., 2] = np.where(peau, pm, oo[..., 2])
''','''oo[..., 2] = np.where(peau, pm, oo[..., 2])
        for m, v, a in encres:                                                                            # encre seule, la livree continue autour ; sur le capot tout blanc, l'encre blanche devient noire
            cc[m] = pc[m] * (1 - a) + (np.float32(.02) if clair and v.min() > .5 else v) * a; oo[m, 1] = np.clip(pr[m] * (1 - a[:, 0]) + .32 * a[:, 0], .05, .9); oo[m, 2] = pm[m] * (1 - a[:, 0])
''')
t=rem(t,'sort([("blanc", None)], BLANC, False)','sort([("blanc", None)], BLANC, False, True)')
ecrit("peindre_moteur.py",t,nl)
t,nl=lit("pieces_capot.py")
# platine et prise NACA : loi de largeur lissee, contour lisse
t=rem(t,'''    t = np.linspace(0, 1, 12); w = np.interp(t, [0, .15, .3, .45, .6, .75, .9, 1], [.08, .13, .24, .41, .60, .82, .97, 1.0]) * larg / 2 + e; G = []
''','''    t = T_NACA; w = _larg_naca(t) * larg / 2 + e; G = []
''')
t=rem(t,'''def naca(c, s0, y0, lg, larg, prof, fin=EXT, bout="interieur_noir", e=0.0):
''','''T_NACA = np.r_[0, .02, np.linspace(.08, 1, 18)]; _larg_naca = _pchip([0, .02, .08, .15, .3, .45, .6, .75, .9, 1], [.02, .06, .10, .14, .245, .41, .61, .82, .96, 1.0])      # stations et loi de largeur de l'entree NACA


def naca(c, s0, y0, lg, larg, prof, fin=EXT, bout="interieur_noir", e=0.0):
''')
a=t.index('    s0, y0, lg, larg, _ = NACA; t = np.linspace(0, 1, 19)'); b=t.index('    def rentre_(P, e):')
t=t[:a]+'''    s0, y0, lg, larg, _ = NACA; bord = lambda k: np.array([(s0 + lg * a + .21 * w * k * a ** 3, abscisse(s0 + lg * a, y=y0 - .25 * (1 - a * a)) + w * k) for a, w in zip(T_NACA, _larg_naca(T_NACA) * larg / 2)]); h, d = bord(-1), bord(1)

    def r(P, n, serre=.6):                                                                      # courbe lisse par les points releves, plus fine pres des bouts
        P = np.array(P, float); L = longueur(P); u = np.linspace(0, 1, n); u = L[-1] * (u * (1 - serre) + serre * (.5 - .5 * np.cos(math.pi * u))); return np.c_[_pchip(L, P[:, 0])(u), _pchip(L, P[:, 1])(u)]
    O = np.vstack([np.array([(s, abscisse(s, y=y)) for s, y in r(P, n, k)])[:-1] for P, n, k in zip(PLATINE, (36, 11, 36), (.75, .5, .75))]); k = len(T_NACA); q = np.linspace(0, 1, 36); q = q * .25 + .75 * (.5 - .5 * np.cos(math.pi * q)); lisse_ = lambda P: np.c_[np.interp(q, T_NACA, P[:, 0]), np.interp(q, T_NACA, P[:, 1])]
    I = np.vstack([lisse_(h)[:-1], np.linspace(h[-1], d[-1], 11)[:-1], lisse_(d)[::-1][:-1]])

'''+t[b:]
# tole du col a fleur de la peinture
t=rem(t,'bande(np.linspace(-X_COL, X_COL, 25), -.03, .035); p = p + bande(np.linspace(-.21, .21, 3), .04, .075)[0] + bande(np.linspace(-.035, .035, 3), .07, .10)[0]','bande(np.linspace(-X_COL, X_COL, 25), -.03, .012); p = p + bande(np.linspace(-.21, .21, 3), .0, .040)[0] + bande(np.linspace(-.035, .035, 3), .035, .062)[0]')
ecrit("pieces_capot.py",t,nl); print("ecrit")
