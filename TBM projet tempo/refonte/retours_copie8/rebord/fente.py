exec(open("refonte/retours_copie8/rebord/croise.py",encoding="utf-8").read().split('res={}')[0])
import pieces6_prise as PR, pieces6_fente as PF; PR.contour(); m,l,x,n=PR._ordinaire(1); PF.perce(1,m,l,x); S=PF._M[1]["S"]
from scipy.optimize import least_squares
def pose(w,p):
    best=None
    for a0 in (-40,0,40):
        s=least_squares(lambda z: proj(w,S.pose(np.array([[z[0],z[1]]]),0.)[0])[0]-p,[a0,27.],bounds=([-110,1],[110,70]),diff_step=1e-3)
        if best is None or s.cost<best.cost: best=s
    return best.x,best.cost
def ech(w,a,b): c=proj(w,S.pose(np.array([[a,b-1.],[a,b+1.],[a-1.,b],[a+1.,b]]),0.)[0]); return np.linalg.norm(c[1]-c[0])/2,np.linalg.norm(c[3]-c[2])/2
P14=[(616,1135),(615.5,1160),(611,1187),(603,1212),(594,1234),(583,1256)]; P96=[(1148.5,187),(1147,207),(1141.5,230),(1134,250),(1125.5,268),(1116,285)]
for nom,w,P in (("p14",w1,P14),("N964BL",w2,P96)):
    print(nom,"(le long, distance au joint) mm")
    for p in P: z,c=pose(w,np.array(p,float)); e=ech(w,*z); print("  px",p,"-> %.1f %.1f"%tuple(z),"cout %.2f"%c,"px/mm travers %.2f long %.2f"%e)
print("notre fente : de",-PF.LONG/2,"a",PF.LONG/2,"a",PF.B_F,"mm du joint ; sens + = ",S.pose(np.array([[-37.,27.],[37.,27.]]),0.)[0][:,1:])
