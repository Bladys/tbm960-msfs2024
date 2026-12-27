import re
f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,n)
i=s.index("TIGE6 = tuple("); j=s.index("\n",i)
s=s[:i]+'TIGE6 = tuple(np.round(np.array(v, float) + _yt * dy / MM + TR_.M(2478.0, 12.0)[:3, 2] * dz / MM, 4) for v, dy, dz in (((23.60, -4.03, -116.66), 4.0, -3.0), ((23.45, -4.00, -117.43), 8.0, 0.0)))          # tige basse : attaches decalees de 5 et 8 mm : elle ne coupe plus le bord de la tranche et passe a 1,7 mm de la poche de charniere, porte ouverte'+s[j:]
r('_rec(TR_, Q_TIGE[0], 13.0, 13, 16.8, 5, .7, 3)','_rec(TR_, Q_TIGE[0], 11.75, 16, 15.7, 5, .7, 3)')
r('_plaque(TR_, l, 13.0, _poly(20, 21.0, 6, .7, pas=30), -1.0, 1.2, .5, "plastique_noir", [_poly(12.6, 16.4, 4.8, .7)])','_plaque(TR_, l, 11.75, _poly(23, 20.0, 6, .7, pas=30), -1.0, 1.0, .4, "plastique_noir", [_poly(15.8, 15.5, 4.9, .7)])')
r('.080, 12, "alu_brosse", .02)','.071, 12, "alu_brosse", .02)'); r('[(-.13, 0), (-.13, .09), (-.06, .135), (.06, .135), (.13, .095), (.13, 0)]','[(-.10, 0), (-.10, .07), (-.05, .105), (.05, .105), (.10, .075), (.10, 0)]')
r('tige(-6.4 / MM, 6.4 / MM, 1.4 / MM','tige(-5.7 / MM, 5.7 / MM, 1.2 / MM'); r('[(y, h, 4.2), (y + 3, .5, 5.5), (y - 3, .5, 5.5)]','[(y, h, 3.0), (y + 3, .5, 5.5), (y - 3, .5, 5.5)]'); r('sx * 4.9','sx * 4.3')
# penes
r('5.4, .6, "acier_phosphate") + tige(-7.6 / MM, 7.6 / MM','4.8, .6, "acier_phosphate") + tige(-6.2 / MM, 6.2 / MM'); r('x0, x1 = px - 11.0','x0, x1 = px - 16.0'); r('PROF_L = 41.0','PROF_L = 44.0'); r('max(H / 2 + 1.5, 10.5)','max(H / 2 + 1.5, 11.0)')
r('FIN_HAUT = "garniture_claire"; FIN_BAS = dict(claire="z_moule_paroi", sombre="z_moule_ebene")','FIN_HAUT = "z_sable"; FIN_BAS = dict(claire="z_cuir_paroi", sombre="z_moule_ebene")')
open(f,"w",encoding="utf-8").write(s)
