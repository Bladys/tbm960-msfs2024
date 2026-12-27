R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
# ---- ouverture du haut du fut : gouttiere ouverte jusqu'au bout
r("""OUV = 65.0                                        # l'ouverture du haut du fut regarde vers l'arriere et l'exterieur (degres depuis l'exterieur) [M] C-GOWX, N101NX""",
"""OUV = 65.0                                        # l'ouverture du haut du fut regarde vers l'arriere et l'exterieur (degres depuis l'exterieur) [M] C-GOWX, N101NX
BORD_OUV = (11.6, .256)                           # son bord exterieur recule vers l'avant en montant : d = .256 (h - 11,6) [M] C-GOWX ; le col de cygne arriere de la porte y passe quand le train est rentre""")
r("""    o = P(math.cos(math.radians(OUV)), 0, -math.sin(math.radians(OUV))); fut = moins(fut, inter(plan(o * 1.05, -o), plan(P(0, 10.95, 0), (0, -1, 0)), plan(P(0, 17.80, 0), UY), r=.20), r=.06)
""","""    # ouverture du haut : gouttiere ouverte jusqu'au bout, vers l'arriere et l'exterieur [P] N101NX
    o = P(math.cos(math.radians(OUV)), 0, -math.sin(math.radians(OUV))); bas = plan(P(0, 10.55, 0), (0, -1, 0)); h0, k = BORD_OUV
    fut = moins(fut, inter(plan(o * 1.05, -o), bas, r=.30), inter(plan(P(0, h0, 0), (0, -k, 1)), plan(P(.9, 0, 0), (-1, 0, 0)), bas, r=.30), r=.05)
""")
r("""    # ame sous le bras, grand conge""","""    f = union(f, inter(union(fut, biais(bras), r=.90), biais(plan(P(.83, 0, 0), UX)), biais(plan(P(-.83, 0, 0), (-1, 0, 0))), plan(P(0, 14.7, 0), (0, -1, 0)), r=.05), r=.04)      # grand conge entre le bras superieur et la plage de la valve [P] C-GOWX
    # ame sous le bras, grand conge""")
r("""    f = union(f, cylindre(P(VT[0], VT[1], .46), P(VT[0], VT[1], VT[2] + .535), 1.42, .15), r=.32)
""","""    f = union(f, cylindre(P(VT[0], VT[1], .46), P(VT[0], VT[1], VT[2] + .77), 1.42, .15), r=.32); f = union(f, cylindre(P(VT[0], VT[1], 0), P(VT[0], VT[1], VT[2] + .59), .57, .03), r=.06)      # en retrait autour de l'epaulement : l'oeil du verin s'incline de 12 degres sur sa rotule pendant le repli
""")
r("cylindre(P(0, 8.9, 0), P(0, 18.14, 0), 1.95, .12)","cylindre(P(0, 8.9, 0), P(0, 18.14, 0), 2.05, .12)"); r("inter(cylindre(P(0, .30, 0), P(0, 18.3, 0), 1.985, .02)","inter(cylindre(P(0, .30, 0), P(0, 18.3, 0), 2.085, .02)")
r("FRONT(0), FRONT(9), OUV, DU))","FRONT(0), FRONT(9), OUV, BORD_OUV, DU))")
# ---- rotules, boulon de l'oeil
r('''def rotule_(zc, R, r, demi):
    """rotule : bague exterieure sertie, noyau spherique perce"""
''','''def rotule_(zc, R, r, demi, noyau=None):
    """rotule : bague exterieure sertie, noyau spherique perce ; noyau : sa demi-largeur"""
    b = noyau or demi + .02; k = ((R * .80) ** 2 - (r + .06) ** 2) / b ** 2
''')
r("s = [(z, math.sqrt((R * .80) ** 2 - z * z * .75)) for z in np.linspace(-demi - .02, demi + .02, 5)]; return q + revolution([(-demi - .02, r)] + s + [(demi + .02, r)]","s = [(z, math.sqrt((R * .80) ** 2 - z * z * k)) for z in np.linspace(-b, b, 5)]; return q + revolution([(-b, r)] + s + [(b, r)]")
r('def p_verin_rotule_tige(): return rotule_(LV, .79, D["verin"] / 2 + .012, .50)','def p_verin_rotule_tige(): return rotule_(LV, .79, D["verin"] / 2 + .012, .50, .57)')
r('return q + revolution([(.535, r - .02), (.535, .72), (.55, .735), (.585, .735), (.60, .72), (.60, r - .02)], 28, "inox", ferme=True).T(M) + creneaux(1.06, .40, r - .01, "cadmium_jaune", e=.15).T(M @ tra(0, 0, .59)) + goup(.50, .14).T(M @ tra(0, 0, .90) @ rot("Z", 30))',
  'return q + revolution([(.575, r - .02), (.575, .50), (.64, .50), (.64, .72), (.655, .735), (.70, .735), (.70, r - .02)], 28, "inox", ferme=True).T(M) + creneaux(1.06, .34, r - .01, "cadmium_jaune", e=.13).T(M @ tra(0, 0, .69)) + goup(.50, .14).T(M @ tra(0, 0, .96) @ rot("Z", 30))')
# ---- compas superieur : passage de l'axe et du bloc dans la racine du levier
r("f = union(f, cylindre(E + P(0, .20, 0), E - P(0, .235, 0), .235, .05), r=.06)\n","f = union(f, cylindre(E + P(0, .20, 0), E - P(0, .235, 0), .235, .05), r=.06)\n        f = moins(f, cylindre(P(-3, 0, 0), P(-1.4, 0, 0), .475, .01), cylindre(P(-3, 0, 0), P(-1.80, 0, 0), .60, .02), r=.02)      # passage de l'axe et du bloc dans la racine du levier\n")
r('.T(MCH @ repere((-1.80, .50, -.38), (-1, 0, 0), UY))','.T(MCH @ repere((-1.80, .62, -.46), (-1, 0, 0), UY))')
r("(.88, 3.74, -.20), (.66, 4.18, -.12), (.76, 4.68, -.08)]","(.88, 3.74, -.20), (.72, 4.15, -.13), (.84, 4.55, -.10), (.875, 4.82, -.06)]")
r('p_bloc_haut(): return bloc_dore(P(0, BF[1], BF[2]), 1.90, BF[0] + .43, .37, .30, (BF[0]','p_bloc_haut(): return bloc_dore(P(0, BF[1], BF[2]), 1.90, BF[0] + .43, .37, .27, (BF[0]')
# ---- tourillons, racleur
r("e = float((paxe(16.12) - paxe(D_TETE[1])) @ AXE); g = float((paxe(-3.46) - paxe(-4.80)) @ AXE)","e = float((paxe(16.04) - paxe(D_TETE[1])) @ AXE); g = float((paxe(-3.46) - paxe(-4.72)) @ AXE)")
r('return rh([(-.035, RC + .012), (-.035, 1.64), (-.015, 1.69), (.10, 1.69), (.10, RC + .012)], 44, "joint_noir", ferme=True)','return rh([(-.035, RC + .028), (-.035, 1.64), (-.015, 1.69), (.10, 1.69), (.10, RC + .028)], 44, "joint_noir", ferme=True)')
r('"[M] photo Daher b, C-GOWX redressée, AOPA de face ; [P] ouverture arrière du haut : C-GOWX et N101NX (non vérifiée sur un 960)"','"[M] photo Daher b, C-GOWX redressée, AOPA de face ; ouverture du haut : [M] bord extérieur C-GOWX, [P] N101NX (pas vue sur un 960)"')
open(F,'w',encoding='utf-8',newline='\n').write(s)
F=R0+'mouv_aile_jambe.py'; s=open(F,encoding='utf-8').read()
r("np.array([.12, -.85, .42])            # sortie","np.array([-.05, -.80, .60])            # sortie")
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
