Z='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/'
def ouvre(n): return open(Z+n,encoding='utf-8',newline='').read()
def garde(n,t): open(Z+n,'w',encoding='utf-8',newline='').write(t)
rate=[]
def r(a,b,n=1):
    global t
    if t.count(a)!=n: rate.append((t.count(a),a[:110])); return
    t=t.replace(a,b)
t=ouvre('neuf/durites.py')
r("V(17.60, 9.70, 65.62), V(18.75, 8.35, 65.92)","V(17.70, 9.80, 65.66), V(18.57, 8.30, 65.97)")
r("V(16.45, 10.32, 67.15), V(16.25, 9.92, 66.98), V(16.75, 9.25, 67.05), V(17.75, 8.62, 67.02), V(18.85, 7.70, 67.15)","V(16.42, 10.28, 67.15), V(16.12, 9.76, 66.98), V(16.48, 8.98, 67.05), V(17.60, 8.40, 67.03), V(18.78, 7.62, 67.15)")
r("V(2.62, 11.75 - dz * .8, 61.0 + ds), V(2.0, 11.55 - dz * .6, 60.4 + ds * .5)]","V(2.62, 11.75 - dz, 61.0 + ds), V(2.0, 11.55 - dz, 60.4 + ds * .5)]")
garde('neuf/durites.py',t); print('durites',rate); rate.clear()
t=ouvre('neuf/compresseur.py')
a="    N = repere(V(6.98, 13.13, 56.68), (-.75, .45, -.48)); p = p + (revolution([(-.54, .0)"
if t.count(a)==1:
    i=t.index(a); j=t.index("\n",i); L=t[i:j]; t=t[:i]+t[j+1:]
    c="    # prise creme de l'embrayage et son cable sous tresse\n"; r(c,"    # la prise creme de l'embrayage et les deux cables noirs passent au-dessus de l'etiquette : cables_clim()\n")
    L=L.replace("p = p + (revolution([","p = (revolution([",1)
else: rate.append((t.count(a),'prise')); L=''
a="    k = C + n * .06 + d * .80; p = p + balaye(souple([k, k + d * .35, V(8.80, 12.62, 55.2)"
if t.count(a)==1:
    i=t.index(a); j=t.index("\n",i); K=t[i:j]; t=t[:i]+t[j+1:]
else: rate.append((t.count(a),'cable')); K=''
print(K[:400])
garde('t/sauve/compresseur_coupe.txt',L+'\n'+K)
G='''def cables_clim():
    """Prise creme de l'embrayage du compresseur et cables noirs qui passent au-dessus de son etiquette [F]."""
'''+L+'''
    u, n, ar = U_CLIM, W_CLIM, np.array([0, 0, -1.0]); c_ = _clim(1.20, 2.018, 53.27); a = c_ + n * .20; b = a + np.array([.0, .10, 0]) + ar * .98 + u * (-.10); d = norme(b - a - n * .06)
    k = a + n * .17 + d * .80; return p + balaye(souple('''+K.split('balaye(souple(',1)[1]+'''


'''
i=t.index("def compresseur_clim("); t=t[:i]+G+t[i:]
garde('neuf/compresseur.py',t); print('compresseur',rate); rate.clear()
t=ouvre('src/pieces_alentour.py')
r("    return c + n_ + q\n\n\n# ================================================================== radiateur d'huile, climatisation","    return c + n_ + q + cables_clim()\n\n\n# ================================================================== radiateur d'huile, climatisation")
r('    """Deux gros faisceaux entre les connecteurs arriere du moteur et la cloison pare-feu, vers le calculateur."""','    """Deux gros faisceaux entre les connecteurs arriere du moteur et la cloison pare-feu, vers le calculateur ; les cables du compresseur."""')
garde('src/pieces_alentour.py',t); print('faisceaux',rate); rate.clear()
t=ouvre('src/decors.py')
r("o=s_(12.84 + 2.66 * .760, 5.37 - 2.66 * .649, 54.53)","o=s_(12.84 + 2.66 * .760, 5.37 - 2.66 * .649, 54.75)")
garde('src/decors.py',t); print('decors',rate)
