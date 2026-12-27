Z='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/'
def ouvre(n): return open(Z+n,encoding='utf-8',newline='').read()
def garde(n,t): open(Z+n,'w',encoding='utf-8',newline='').write(t)
rate=[]
def r(a,b,n=1):
    global t
    if t.count(a)!=n: rate.append((t.count(a),a[:110])); return
    t=t.replace(a,b)
def ligne(debut, neuf):
    """remplace de 'debut' a la fin de la ligne"""
    global t
    if t.count(debut)!=1: rate.append((t.count(debut),debut[:110])); return
    i=t.index(debut); j=t.index("\n",i); t=t[:i]+neuf+t[j:]
# ------------------------------------------------------------- durites
t=ouvre('neuf/durites.py')
r("V(16.55, 10.60, 65.60), V(17.30, 9.50, 65.70), V(18.6, 8.2, 65.95)","V(16.60, 10.70, 65.58), V(17.60, 9.70, 65.62), V(18.75, 8.35, 65.92)")
r("V(16.35, 10.30, 66.95), V(16.12, 9.85, 66.62), V(16.60, 9.25, 66.65), V(17.6, 8.72, 66.85), V(18.8, 7.70, 67.12)","V(16.45, 10.32, 67.15), V(16.25, 9.92, 66.98), V(16.75, 9.25, 67.05), V(17.75, 8.62, 67.02), V(18.85, 7.70, 67.15)")
r("r, n=16); r_ = r_ + q","r, n=13); r_ = r_ + q",2); r("pas=.55, n=14):","pas=.6, n=12):"); r("P = allege(souple(pts, pas), 5.0); k = np.arange(len(P))","P = allege(souple(pts, pas), 6.5); k = np.arange(len(P))")
r("(r + w + .01) ** 2","(r + w + (.05 if y > 7 else .015)) ** 2")
r("V(5.40, 14.62, 66.90), V(4.20, 14.42, 65.95), V(3.75, 13.90, 64.90), V(3.45, 13.30, 64.35), V(3.08, 12.72, 64.06)]","V(5.60, 14.62, 66.90), V(4.50, 14.42, 65.95), V(4.10, 13.90, 64.90), V(3.80, 13.30, 64.35), V(3.45, 12.72, 64.06)]")
r("[V(2.95, 11.9, 63.95), V(3.3, 10.4, 64.2)","[V(3.35, 11.9, 63.95), V(3.6, 10.4, 64.2)"); r("lien(P1, V(3.64, 13.78, 64.70)","lien(P1, V(4.0, 13.78, 64.72)")
r("V(12.95, 12.40, 65.62), V(13.02, 11.5, 65.48), V(12.9, 10.3, 65.55), V(11.9, 8.2, 66.2), V(9.6, 5.6, 66.9)]","V(12.92, 12.35, 65.66), V(12.90, 11.5, 65.55), V(12.4, 10.3, 65.2), V(11.2, 8.2, 65.2), V(9.2, 5.9, 66.0), V(8.3, 5.3, 66.3)]")
r("V(12.86, 12.60, 66.05), V(12.95, 11.9, 65.78), V(12.95, 10.9, 65.75), V(12.4, 9.0, 66.1), V(10.6, 6.2, 66.9)]","V(12.80, 12.60, 66.05), V(12.72, 11.9, 65.95), V(12.70, 10.9, 65.75), V(12.0, 8.9, 65.45), V(10.2, 6.6, 66.05), V(8.5, 5.6, 66.4)]")
r("for dx, dz in ((0, 0), (.55, .32)):","for dz, ds in ((0, 0), (.56, .12)):")
ligne("        q, X = dur([V(3.35 + dx,",'        q, X = dur([V(2.68, 13.95 - dz, 70.9), V(2.68, 13.95 - dz, 67.6), V(2.68, 13.75 - dz, 65.0 + ds), V(2.68, 13.22 - dz, 63.75 + ds), V(2.68, 12.30 - dz, 62.1 + ds), V(2.62, 11.75 - dz * .8, 61.0 + ds), V(2.0, 11.55 - dz * .6, 60.4 + ds * .5)], .25, "gaine_noire", .7, 9); h = h + q')
a="    for pts, dd in (([V(6.98, 13.25, 58.62)"; b="        P = allege(souple(pts, .6), 6.0); L_ = longueur(P)"
if t.count(a)==1 and b in t:
    i=t.index(a); j=t.index(b)
    t=t[:i]+'''    for pts, dd in (([V(5.05, 13.32, 58.0), V(4.55, 13.42, 57.75), V(3.70, 13.35, 57.48), V(1.5, 13.0, 57.2), V(-.6, 12.55, 57.3), V(-2.2, 12.2, 57.95), V(-3.0, 12.0, 59.5), V(-2.95, 12.0, 61.5), V(-2.35, 12.0, 63.6), V(-2.1, 12.0, 66.5), V(-2.1, 12.0, 70.9)], (.55, 1.75, 5.2, 11.0)),
                    ([V(5.30, 13.10, 56.05), V(4.90, 13.12, 55.55), V(4.30, 13.10, 54.95), V(3.60, 13.05, 54.55), V(2.4, 12.95, 54.45), V(.2, 12.65, 54.95), V(-1.8, 12.36, 56.2), V(-3.6, 12.12, 57.6), V(-4.45, 12.0, 59.6), V(-4.35, 12.0, 62.2), V(-3.6, 12.0, 65.0), V(-3.4, 12.0, 70.9)], (.55, 1.85, 5.8, 12.0))):
'''+t[j:]
else: rate.append((t.count(a),'roses'))
r("np.arange(len(P)))), 16, \"manchon_rose\"","np.arange(len(P)))), 14, \"manchon_rose\"")
r('r_ = r_ + tube(-.19, .19, .58, .632, 18, "inox" if i == 0 else "cable_blanc", .01).T(repere(a, t)) + (somme([tube(e - .012, e + .012, .60, .636, 16, "interieur_noir").T(repere(a, t)) for e in (-.10, 0, .10)]) if i else Piece())',
  'r_ = r_ + revolution([(-.19, .59), (-.19, .63), (.19, .63), (.19, .59)], 16, "inox" if i == 0 else "cable_blanc").T(repere(a, t)) + (somme([revolution([(e - .014, .634), (e + .014, .634)], 16, "interieur_noir").T(repere(a, t)) for e in (-.10, 0, .10)]) if i else Piece())')
r("    # carburant : cloison vers rechauffeur","    n_ = n_ + balaye(souple([V(6.35, 12.35, 57.1), V(6.0, 12.95, 56.65), V(5.20, 13.10, 55.93)], .3), .27, 12, \"alu_coule\") + balaye(souple([V(6.2, 12.5, 58.3), V(5.75, 13.1, 58.22), V(4.95, 13.34, 57.95)], .3), .27, 12, \"alu_coule\")          # coudes d'aluminium entre le compresseur et les deux gaines [E]\n    # carburant : cloison vers rechauffeur")
garde('neuf/durites.py',t); print('durites', rate); rate.clear()
# ------------------------------------------------------------- compresseur
t=ouvre('neuf/compresseur.py')
ligne("    k = (N @ np.array([0, 0, 1.55, 1]))[:3]; return p + balaye(souple([",'''    k = (N @ np.array([0, 0, 1.55, 1]))[:3]; b = V(9.70, 9.80, 53.70)                                                         # b : depart de la tresse verte qui file vers l'avant ; le cable la rejoint sous un manchon noir ferme
    return p + balaye(souple([k, k - n * .42, V(8.62, 9.42, 53.40), V(9.10, 9.16, 53.58), b + np.array([.03, -.42, .02])], .25), .105, 8, "gaine_noire") + ligature(k - n * .30, n, .135, u) + revolution([(-.06, 0), (-.05, .11), (.0, .155), (.55, .165), (.62, .14)], 12, "caoutchouc_noir").T(repere(b, (.11, -.99, .04)))''')
r("V(7.25, 12.72, 58.95), V(7.45, 12.30, 59.45), V(7.55, 12.0, 59.85)]","V(7.25, 12.75, 58.95), V(7.42, 12.42, 59.40), V(7.45, 12.0, 59.75)]")
r('(e + .82, 2.21), (e + .87, 2.13), (e + .87, 1.95)], 52, "noir_brillant", seuil=30)','(e + .82, 2.21), (e + .87, 2.13), (e + .87, 1.95)], 44, "noir_brillant", seuil=30)')
r('(61.47, 1.84), (61.72, 1.80)], 48, f, seuil=32)','(61.47, 1.84), (61.72, 1.80)], 38, f, seuil=32)'); r("enveloppe([(0, 0, .25), (-.55, 0, .34)], 20)","enveloppe([(0, 0, .25), (-.55, 0, .34)], 14)")
r('(e + 1.29, .3), (e + 1.29, 0)], 44, "noir_brillant", seuil=30)','(e + 1.29, .3), (e + 1.29, 0)], 36, "noir_brillant", seuil=30)'); r('(1.60, .20), (1.62, .10)], 24, "nickel", seuil=30)','(1.60, .20), (1.62, .10)], 16, "nickel", seuil=30)')
r('], 20, "rouge_vif", seuil=50)','], 15, "rouge_vif", seuil=50)',2)
garde('neuf/compresseur.py',t); print('compresseur', rate); rate.clear()
# ------------------------------------------------------------- alternateur
t=ouvre('neuf/alternateur.py')
r("bloc(rect(.62, .30, .12, 1.98, 0), 54.40, 54.52, .02, \"interieur_noir\")","extrusion(rect(.62, .30, 0, 1.98, 0), 54.38, 54.412, fin=\"interieur_noir\")")
r("bloc(enveloppe([(*q, .34), (*r, .50)], 18)","bloc(enveloppe([(*q, .34), (*r, .50)], 12)"); r("bloc(enveloppe([(*q, .33), (*r, .52)], 16)","bloc(enveloppe([(*q, .33), (*r, .52)], 11)")
r("for i in range(6) for d, w in ((0, .135), (.018, .155))]","for i in range(6 if a == 83 else 0) for d, w in ((0, .135), (.018, .155))]")
r("(58.40, 2.60), (58.42, 1.9), (58.42, 1.0)], 56, f, seuil=26)","(58.40, 2.60), (58.42, 1.9), (58.42, 1.0)], 44, f, seuil=26)"); r("(56.16, 2.66), (56.20, 2.55)], 56, f, seuil=24)","(56.16, 2.66), (56.20, 2.55)], 48, f, seuil=24)"); r("[(56.18, 2.585), (57.32, 2.585)], 56,","[(56.18, 2.585), (57.32, 2.585)], 48,")
r("], 64, \"acier_sombre\"","], 48, \"acier_sombre\"",t.count("], 64, \"acier_sombre\"")); r("], 64, \"alu_brut\"","], 48, \"alu_brut\"",t.count("], 64, \"alu_brut\"")); r("], 48, g, seuil=30)","], 38, g, seuil=30)",t.count("], 48, g, seuil=30)"))
ligne("(balaye(souple([w - v * .1, w + v * .35, V(*fin_)",'(balaye(souple([w - v * .1, w + v * .35, V(15.30, 4.55, 53.40), V(15.35, 3.55, 53.25), V(14.85, 2.75, 53.2), V(14.25, 2.05, 53.62), V(13.98, 1.92, 53.98)], .35), .10, 8, "gaine_noire") if fin_ else balaye(souple([w - v * .1, w + v * .42, V(13.52, 5.7, 53.02), V(13.50, 4.4, 52.95), V(13.75, 3.0, 53.0), V(14.05, 1.9, 52.85), V(14.25, .7, 52.80)], .4), .10, 8, "gaine_noire"))')
r("V(10.7, 2.35, 54.55), V(9.6, 3.1, 55.0), V(8.6, 3.9, 55.4)], .4)","V(11.62, 1.92, 54.75), V(11.80, 1.80, 56.0), V(11.55, 1.75, 57.5), V(10.7, 1.85, 59.2), V(9.6, 1.95, 61.2), V(8.5, 2.0, 63.2), V(7.3, 2.05, 64.8)], .5)")
garde('neuf/alternateur.py',t); print('alternateur', rate); rate.clear()
# ------------------------------------------------------------- demarreur : ce qui ne se voit pas
t=ouvre('src/pieces_alentour.py')
r("p = p + chc(.17).T(M @ tra(*polaire(2.78, 45 * i + 10), 64.2) @ rot(\"X\", 180)) + chc(.17).T(M @ tra(*polaire(2.7, 45 * i), 69.42))","p = p + bombee(.17, \"visserie\", 8).T(M @ tra(*polaire(2.78, 45 * i + 10), 64.2) @ rot(\"X\", 180)) + bombee(.17, \"visserie\", 8).T(M @ tra(*polaire(2.7, 45 * i), 69.42))")
r("p = p + bloc(rect(.42, .60, .12), 3.0, 3.07, .01, \"interieur_noir\").T(repere((M @ np.array([0, 0, 68.95, 1]))[:3]","p = p + extrusion(rect(.42, .60, 0), 3.0, 3.07, fin=\"interieur_noir\").T(repere((M @ np.array([0, 0, 68.95, 1]))[:3]")
r("(61.80, 2.1), (63.48, 2.0), (63.55, 2.1)], 52, \"acier_sombre\", seuil=30)","(61.80, 2.1), (63.48, 2.0), (63.55, 2.1)], 44, \"acier_sombre\", seuil=30)"); r("(60.67, 1.46), (60.67, 1.2)], 52, \"alu_brut\", seuil=20)","(60.67, 1.46), (60.67, 1.2)], 40, \"alu_brut\", seuil=20)")
garde('src/pieces_alentour.py',t); print('demarreur', rate)
