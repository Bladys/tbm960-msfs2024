# meme point vu sur les deux photos : (t,s) lu a hauteur h donnee sur chacune ; la bonne hauteur est celle ou les deux lectures se rejoignent
src=open("refonte/retours_copie8/porte/tri_bouts.py",encoding="utf-8").read(); exec(src[:src.index("def tsh(p)")])
def lire(w,a,h): r=least_squares(lambda v:pj(w,P_(v[0],v[1])+nrm(v[0],v[1])*h/25.4)-a,[50.,40.]); return r.x
import re
Z=float(__import__("os").environ.get("Z","2.04")); 
Q34=lambda x,y:np.array([X0+x/Z,Y0+y/Z])
ap=open("refonte/retours_copie8/porte/apercu_n.py",encoding="utf-8").read(); m=re.search(r'v=="p34": I=photo\(w1,P1,\((\d+),(\d+),(\d+),(\d+)\),([\d.]+)\)',ap); X0,Y0=float(m[1]),float(m[2]); Z=float(m[5]); print("decoupe",m.groups())
for nom,a,b in (("bout haut de fente",PL(1296,1000),Q34(147,184)),("bout bas de fente",PL(1350,1205),Q34(240,382)),("milieu de fente",PL(1322,1100),Q34(190,285))):
    print(nom,*["h%d: FH t %.0f s %.0f / p14 t %.0f s %.0f |"%(h,*lire(w1,a,h),*lire(w2,b,h)) for h in (0,8,16,24)])
# coins de la plaque lus sur p14 (faible contraste) : bas de plaque pres du pli, haut pres du pli
for nom,b in (("coin bas pli p14",Q34(432,418)),("coin haut pli p14",Q34(330,200)),("bas levre p14",Q34(262,420))): print(nom,*["h%d: t %.0f s %.0f |"%(h,*lire(w2,b,h)) for h in (0,12,24)])
