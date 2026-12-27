# TBM 850 N883CA, volets LDG, vue de cote : le bord avant du carenage mobile (fixe au volet) se separe de la coupe arriere du carenage fixe.
# Au repos les deux coins bas coincident -> rotation 34 deg -> centre
import math, itertools, random
s_near,s_far=231/2/.450, 226/2/.450   # px/m roues gauche et droite (pneu 18x5.5 : diametre 0.450 +- .007)
def ech(y): return (s_near+s_far)/2+(s_near-s_far)/2*y/1.94
def centre(dx,dyup,th):
    c=math.cos(th)-1; s=math.sin(th)     # rotation bord de fuite vers le bas, x vers l'arriere, y haut
    # dx = x0*c + y0*s ; dy = -x0*s + y0*c
    det=c*c+s*s
    return (c*dx - s*dyup)/det, (s*dx + c*dyup)/det
random.seed(1)
for n,y,fix,mob,prof in (('externe',5.05,(1278,1364.5),(1303,1372),None),('central',2.85,(1403.5,1433),(1436,1443.5),None)):
    k=ech(y); dx=(mob[0]-fix[0])/k*1000; dy=-(mob[1]-fix[1])/k*1000
    x0,y0=centre(dx,dy,math.radians(34))
    X=[];Y=[]
    for _ in range(4000):
        kk=k*(1+random.gauss(0,.016)); e=lambda: random.gauss(0,1.3)
        a,b=centre((mob[0]-fix[0]+e())/kk*1000,-(mob[1]-fix[1]+e())/kk*1000,math.radians(34+random.gauss(0,1)))
        X.append(a);Y.append(b)
    import statistics as st
    print(n,'echelle px/m',round(k,1),'deplacement mm',round(dx),round(dy),'coin fixe par rapport au centre: x',round(x0),'+-',round(st.pstdev(X)),' y',round(y0),'+-',round(st.pstdev(Y)))
