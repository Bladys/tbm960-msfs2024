# dessus : points du toit vus sur deux ou trois photos
import sys; sys.path.insert(0,sys.argv[1])
exec(open(sys.argv[1]+"/tri2.py").read().split("paires=[")[0])
c1=charge2("960b.pkl"); c2=charge2("980g.pkl")
def t(n,l,x0=(6,0,1.65)):
    r=least_squares(lambda q:np.concatenate([(k.proj(q)-np.array(p,float))*w for k,p,w in l]),x0); print(f"   {n:34s} bras {r.x[0]:.3f} y {r.x[1]:+.3f} Z {r.x[2]:.3f} ecart {np.abs(r.fun).max():.1f}")
# plot GPS : sur 980_3 le plot proche = droit ; sur les vues gauches le plot proche = gauche
t("GPS droit centre",[(A,(2072,890),1.),(c1,(2533.5,1568),.45),(c2,(4065.5,1577),2.)],(5.2,-.1,1.6))
t("GPS gauche centre",[(A,(2095,878),1.),(c1,(2560,1582),.45),(c2,(4078.5,1586),2.)],(5.2,.1,1.6))
t("plot ovale centre",[(A,(1781,872),1.),(c1,(2717,1573.5),.45),(c2,(4194,1555),2.)],(6.5,0,1.6))
t("GA58 centre du socle",[(A,(1928,880),1.),(c1,(2633,1575),.45),(c2,(4135,1568),2.)],(5.9,0,1.6))
t("GA58 lame droite haut milieu",[(A,(1912,856.2),1.),(c1,(2636,1541.5),.45)],(5.9,-.06,1.7))
t("GA58 lame gauche haut milieu",[(A,(1929,848.7),1.),(c1,(2659.5,1553),.45)],(5.9,.06,1.7))
t("COM2 pied milieu",[(A,(1701,872),1.),(c1,(2763,1583),.45),(c2,(4225.5,1549),2.)],(6.9,0,1.6))
t("COM2 sommet",[(A,(1661,791),1.),(c1,(2807,1488),.45),(c2,(4247.5,1505.5),2.)],(6.95,0,1.85))
t("COM2 bout du fouet",[(A,(1606,789),1.),(c1,(2837,1493.5),.45),(c2,(4270,1502),2.)],(7.2,0,1.84))
t("fouet ELT bout",[(A,(1272.5,784),1.),(c1,(2896,1441),.45),(c2,(4344.5,1452.5),2.)],(8.5,-.15,1.87))
t("fouet ELT pied",[(A,(1375,893),1.),(c2,(4314,1510),2.)],(8.1,-.15,1.55))
t("dard haut AR",[(A,(796,877),1.),(c1,(3175.5,1629.5),.45),(c2,(4575.5,1489),2.)],(11.2,0,1.44))
