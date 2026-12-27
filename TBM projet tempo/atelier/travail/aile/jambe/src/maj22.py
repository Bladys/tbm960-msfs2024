R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
# grande rondelle : chanfrein cache en moins
r('(.72, .56), (.72, .88), (.735, .90), (.775, .90)','(.72, .56), (.72, .90), (.775, .90)')
# bloc dore : bague noire fine autour du bout de l'axe [M] photo e ; patte arrondie et plus mince
r('''patte = (u, demi-epaisseur) : aminci a partir de u ; axe : centre de la bague noire s'il differe du bloc"""''','''patte = (u, demi-epaisseur) : aminci et arrondi a partir de u ; axe : centre de la bague noire s'il differe du bloc, elle est alors ouverte et on voit le bout de l'axe [M] photo Daher e"""''')
r('adouci([(patte[0] - .04, ha), (u1, ha), (u1, hb), (patte[0] - .04, hb)], [0, .07, .07, 0], 45)','adouci([(patte[0] - .04, ha), (u1, ha), (u1, hb), (patte[0] - .04, hb)], [0, .30, .30, 0], 45)')
r('return q + rx([(u0 - .08, 0), (u0 - .08, .50), (u0 - .06, .52), (u0 + .03, .52), (u0 + .03, 0)], *((y, z) if axe is None else axe[1:]), 24, "noir_satin")',
  'return q + (rx([(u0 - .08, 0), (u0 - .08, .50), (u0 - .06, .52), (u0 + .03, .52), (u0 + .03, 0)], y, z, 24, "noir_satin") if axe is None else rx([(u0 - .09, .45), (u0 - .09, .62), (u0 - .015, .62), (u0 - .015, .45)], *axe[1:], 24, "noir_satin", ferme=True))')
r('1.90, BF[0] + .43, .37, .25, (BF[0], 0, .25), (2.09, .145), H0)','1.90, BF[0] + .40, .355, .25, (BF[0], 0, .25), (2.09, .115), H0)')
# collier noir au ras du conduit
r('bague(A, t, .205, .26, "noir_satin", 12, .08, .02)','bague(A, t, .205, .26, "noir_satin", 12, .05, .02)')
# films sous les deux etiquettes cintrees : l'etiquette commune est posee a .010 in au-dessus de sa piece, moins que la fleche des facettes
r('''def ovale(a, b, n=18):''','''def film(M, a, L, l, R, n, fin):
    """bande cintree de n facettes, centree sur l'azimut a (degres) du repere M (axe z), longueur L = (z0, z1), largeur l en projection : l'etiquette posee dessus ne coupe plus les facettes de la piece"""
    t = math.degrees(math.asin((l - .006) / 2 / R)); return _rev([(L[0], R), (L[1], R)], n, fin, ang0=a - t, tour=2 * t).T(M)


def ovale(a, b, n=18):''')
r('''    a("BOUCHON_HAUT", p_bouchons()''','''    a("FILM_PLACARD", film(AXH, math.degrees(math.atan2(-.035, -.9994)), (.32, 1.12), 2.05, 2.252, 7, "train_blanc"), "JAMBE", "Placard de pression des pneus, collé sur le fût", "[P] photo Daher b", (0, 0, 0), niv=1, ouvert=1)
    a("BOUCHON_HAUT", p_bouchons()''')
r('''    for a in (60, 180, 300): q = q + bloc([(15.86, .70)''','''    q = q + film(MV_, math.degrees(math.atan2(.94, -.35)), (1.645, 4.195), 1.32, 1.153, 5, "alu_brosse")      # plaque Hydro Leduc
    for a in (60, 180, 300): q = q + bloc([(15.86, .70)''')
r('_d("placard_pression", "JAMBE_FUT", BASE + P(0, .72, 0) + _np * 2.24','_d("placard_pression", "JAMBE_FILM_PLACARD", BASE + P(0, .72, 0) + _np * 2.252')
r('_d("plaque_verin", "JAMBE_VERIN_CORPS", tv([(-.40, 1.07, 2.92)])[0]','_d("plaque_verin", "JAMBE_VERIN_CORPS", tv([(-.4023, 1.0805, 2.92)])[0]')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
