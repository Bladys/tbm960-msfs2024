import sys; sys.dont_write_bytecode=True
from zoomc import *
def fil(c,v,x0,y0,k,L,col,ferme=True):
    d=ImageDraw.Draw(c); P=[((u[0]-x0)*k,(u[1]-y0)*k) for u in pj(v,[glob(p) for p in L])]; P=P+[P[0]] if ferme else P; d.line(P,fill=col,width=2)
R1,R2,E1,E2=(-.21,.40,1.66),(-.02,.42,3.22),(-3.46,.18,1.74),(-3.48,.07,3.10); T0=[(0,-.02,1.59),(0,.27,2.87),(0,.02,2.91),(0,-.82,1.81)]
def ronds(c,v,x0,y0,k):
    for r,x in ((1.45,-.4),(1.45,.4),(.92,-.4)): fil(c,v,x0,y0,k,[(x,r*math.cos(a),r*math.sin(a)) for a in np.linspace(0,2*math.pi,60)],(255,120,0))
L=[]
for v,x0,y0,x1,y1,k in (("lh3",595,140,750,235,7),("lh2",735,370,845,490,7),("lh4",560,300,730,410,6),("lh1",650,375,775,470,7)):
    c=z(v,x0,y0,x1,y1,k,pts=(("R1",R1),("R2",R2),("E1",E1),("E2",E2))); fil(c,v,x0,y0,k,[R1,R2,E2,E1],(255,60,60)); fil(c,v,x0,y0,k,T0,(60,255,60)); ronds(c,v,x0,y0,k); L.append(c)
pl("q_tole3",L)
