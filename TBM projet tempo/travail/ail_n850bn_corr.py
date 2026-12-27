# redresse l'aileron gauche du TBM 850 N850BN vu de dessous (homographie sur ses 4 coins)
import numpy as np
C4=lambda x,y:(1470+x/4,560+y/4)      # recadrage x4
C10=lambda x,y:(1540+x/10,720+y/10)   # recadrage x10
# coins : px -> (|x| m, distance en mm devant le bord de fuite INTERIEUR, axe avion)
inch=25.4
img=[C4(1195,185),C4(235,800),C4(1600,360),C4(680,995)]
# bord de fuite a -182.0 (int) et -178.5 (ext) ; fente avant dessous a -162.8 (int) et -161.5 (ext) d'apres RIAT 2019
pl=[(6.10,-162.25),(5.10,-163.76),(6.10,-178.5),(5.10,-182.0)]   # fente avant corrigee de la parallaxe RIAT
A=[];b=[]
for (u,v),(x,a) in zip(img,pl):
    A+= [[u,v,1,0,0,0,-x*u,-x*v],[0,0,0,u,v,1,-a*u,-a*v]]; b+=[x,a]
h=np.append(np.linalg.solve(np.array(A),np.array(b)),1).reshape(3,3)
def P(u,v):
    q=h@np.array([u,v,1]); return q[0]/q[2],q[1]/q[2]
te=lambda x:-182.0+3.5*(x-5.10)
for n,p in (("vis avant A",C10(710,615)),("vis exterieure B",C10(965,605)),("vis interieure C",C10(760,740)),
            ("bosse : pointe avant",C10(815,632)),("bosse : ligne de compensateur, cote ext",C10(1040,680)),("bosse : ligne de compensateur, cote int",C10(1030,750)),
            ("demi-bosse arriere, pointe",C10(1160,758)),
            ("ligne compensateur int",C4(700,890)),("ligne compensateur milieu",C4(1110,622)),("ligne compensateur ext",C4(1520,330)),
            ("meche base",C4(1295,562)),("meche bout",C4(1465,655))):
    x,a=P(*p); print("%-42s |x| %.3f m (%.1f in)  a %.1f in  soit %.0f mm devant le bord de fuite"%(n,x,x/0.0254,a,(a-te(x))*inch))
