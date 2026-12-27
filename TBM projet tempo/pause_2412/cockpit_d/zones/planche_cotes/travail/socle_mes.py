# socle_mes.py : contour avant du socle du frein sur la photo E : points lus -> (x', y') pour plusieurs profondeurs z'
import sys; sys.path.insert(0,"."); sys.path.insert(0,"../src")
import ortho as O, numpy as np
from scipy.optimize import least_squares
P0=O.H_de("bas",np.array([-319.3]),np.array([-41.5]),0.0)[0]
def px(a): a=np.atleast_2d(np.array(a,float)); return O.proj(O.C["E"],O.Pinv(P0+np.c_[-a[:,0],a[:,1],-a[:,2]]/25.4))
q=O.proj(O.C["E"],O.Pinv(O.H_de("bas",np.array([-342,-292,-292,-342]),np.array([-64,-64,-18,-18]),0.0))); x0,y0=q.min(0); e=1400/(q[:,0].max()-x0)
I=lambda a:(px(a)-(x0,y0))*e; D=lambda X,Y:np.array([X,Y])*1.09
J=I([(0,0,0),(1,0,0),(0,1,0),(0,0,1)]); print("origine",J[0].round(0),"d/x'",(J[1]-J[0]).round(1),"d/y'",(J[2]-J[0]).round(1),"d/z'",(J[3]-J[0]).round(1))
def inv(p,z): return least_squares(lambda w:I([(w[0],w[1],z)])[0]-p,[0,0]).x
if __name__=="__main__":
    ext=[(490,1060),(478,880),(470,720),(466,600),(478,500),(510,425),(560,360),(620,312),(680,288),(730,280),(790,296),(845,325)]
    print("bande avant, bord exterieur")
    for z in (6,8,9.9,11.5): print(" z' %.1f"%z,[tuple(inv(D(*p),z).round(1)) for p in ext])
    # contour au ras de la tole : z' = -TG*y'
    TG=.4537
    def tole(p): return least_squares(lambda w:I([(w[0],w[1],-TG*w[1])])[0]-p,[0,0]).x
    print("contour sur la tole",[tuple(tole(D(*p)).round(1)) for p in ((372,268),(430,225),(480,208),(530,200),(590,208),(650,232),(715,270),(440,1130),(700,1145),(1035,1138),(1010,1035))])
    print("bande laterale (arete arriere ?)",[tuple(tole(D(*p)).round(1)) for p in ((340,470),(355,600),(385,740),(415,900),(440,1060))])
