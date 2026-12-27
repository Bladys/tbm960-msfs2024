R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
# ---- fut : bout ouvert, epaulement plus fin
r("cylindre(P(0, 8.9, 0), P(0, 18.14, 0), 2.05, .12)","cylindre(P(0, 8.9, 0), P(0, 20, 0), 2.05, .12)"); r("inter(cylindre(P(0, .30, 0), P(0, 18.3, 0), 2.085, .02)","inter(cylindre(P(0, .30, 0), P(0, 18.7, 0), 2.085, .02)")
r("P(VT[0], VT[1], VT[2] + .59), .57, .03), r=.06)      # en retrait autour de l'epaulement :","P(VT[0], VT[1], VT[2] + .645), .52, .03), r=.06)      # en retrait autour de l'epaulement :")
# ---- rotule de l'oeil de tige : la bague suit l'oeil, le noyau reste sur le boulon
r('''def rotule_(zc, R, r, demi, noyau=None):
    """rotule : bague exterieure sertie, noyau spherique perce ; noyau : sa demi-largeur"""
    b = noyau or demi + .02; k = ((R * .80) ** 2 - (r + .06) ** 2) / b ** 2
''','''def noyau_(R, r, b):
    """noyau spherique perce, de demi-largeur b, autour de z"""
    k = ((R * .80) ** 2 - (r + .06) ** 2) / b ** 2; return revolution([(-b, r)] + [(z, math.sqrt((R * .80) ** 2 - z * z * k)) for z in np.linspace(-b, b, 5)] + [(b, r)], 28, "inox_poli", ferme=True, seuil=50)


def rotule_(zc, R, r, demi, noyau=True):
    """rotule : bague exterieure sertie et, s'il ne tourne pas avec une autre piece, son noyau"""
''')
i=s.index("    s = [(z, math.sqrt((R * .80) ** 2 - z * z * k))"); j=s.index("\n",i); s=s[:i]+"    return q + noyau_(R, r, demi + .02).T(M) if noyau else q"+s[j:]
r('return rotule_(LV, .79, D["verin"] / 2 + .012, .50, .57)','return rotule_(LV, .79, D["verin"] / 2 + .012, .50, False)')
r('"""boulon creux de l\'oeil de tige : tete devant le bossage, rondelle grise, ecrou crenele dore, goupille ;','"""boulon creux de l\'oeil de tige et noyau de sa rotule, serre dessus : tete devant le bossage, rondelle grise, ecrou crenele dore, goupille ;')
r('return q + revolution([(.575, r - .02), (.575, .50), (.64, .50), (.64, .72), (.655, .735), (.70, .735), (.70, r - .02)], 28, "inox", ferme=True).T(M)','return q + noyau_(.79, r - .004, .645).T(M) + revolution([(.635, r - .02), (.635, .57), (.65, .585), (.70, .585), (.70, r - .02)], 28, "inox", ferme=True).T(M)')
# ---- tourillons
r("paxe(16.04)","paxe(15.92)")
# ---- bloc du haut : patte amincie et rotule de la bielle de porte
r('''def bloc_dore(C, u0, u1, h2, d2, trou=None):
    """bloc usine cadmie au bout exterieur d'un axe de compas ; trou = (u, h, rayon) perce le long de d"""
''','''def bloc_dore(C, u0, u1, h2, d2, trou=None, patte=None):
    """bloc usine cadmie au bout exterieur d'un axe de compas ; trou = (u, h, rayon) perce le long de d ; patte = (u, demi-epaisseur) : aminci a partir de u"""
''')
r('''    return bloc(c, -d2, d2, .035, "cadmium_jaune", bas=.035, trous=t).T(M) + rx([(u0 - .10, 0), (u0 - .10, .50), (u0 - .08, .52), (u0 + .03, .52), (u0 + .03, 0)], y, z, 24, "noir_satin")
''','''    q = bloc(c, -d2, d2, .035, "cadmium_jaune", bas=.035, trous=t).T(M) if patte is None else bloc([(u0, ha), (patte[0], ha), (patte[0], hb), (u0, hb)], -d2, d2, .03, "cadmium_jaune", bas=.03).T(M) + bloc(adouci([(patte[0] - .04, ha), (u1, ha), (u1, hb), (patte[0] - .04, hb)], [0, .07, .07, 0], 45), -patte[1], patte[1], .03, "cadmium_jaune", bas=.03, trous=t).T(M)
    return q + rx([(u0 - .08, 0), (u0 - .08, .50), (u0 - .06, .52), (u0 + .03, .52), (u0 + .03, 0)], y, z, 24, "noir_satin")
''')
i=s.index("def p_bloc_haut()"); j=s.index("\n",i)
s=s[:i]+'''def p_bloc_haut():
    """la bielle de la porte s'incline jusqu'a 25 degres par rapport a la jambe : patte mince et noyau de rotule entre les joues de sa chape [E]"""
    r = D["bielle"] / 2; q = bloc_dore(P(0, BF[1], BF[2]), 1.90, BF[0] + .43, .37, .27, (BF[0], 0, .19), (2.09, .145))
    return q + revolution([(-.27, r), (-.27, .175), (-.255, .19), (.255, .19), (.27, .175), (.27, r)], 14, "inox_poli", ferme=True).T(repere(BF, UZ, UX))'''+s[j:]
# ---- conduit du frein : passe devant le bras superieur, cote fuselage
r("C1 = [(-.62, 16.05, 3.25), (-.60, 15.2, 3.28), (-.30, 14.0, 3.18), (.12, 12.6, 3.12), (.42, 11.5, 3.12), (.48, 10.7, 3.15),","C1 = [(-.97, 16.05, 3.12), (-.97, 14.9, 3.16), (-.95, 14.1, 3.17), (-.87, 13.48, 3.16), (-.62, 13.0, 3.14), (-.28, 12.45, 3.12), (.08, 11.88, 3.12), (.35, 11.3, 3.12), (.48, 10.7, 3.15),")
r("# [M] photo Daher b : droit dans la fenetre, puis par-dessus l'ame du bras, vers l'exterieur","# [M] photo Daher b jusqu'a h 12 : droit dans la fenetre, puis par-dessus l'ame du bras, vers l'exterieur ; [E] plus haut, le long du bras superieur, cote fuselage")
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
