# camera de N330KT (n330kt_ml.jpg) calee sur le bord avant de la baie de cabine, les hublots droits et le tube de la main courante ; puis profondeur de la genouillere avec N2PD
import sys; sys.path.insert(0,"."); sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np, itertools
from scipy.optimize import least_squares
import cotes_fuselage as F, surface_fuselage as S
from genou_fit import coupe_plan, rayon
from rangee3 import Rm, proj, ray
def H(s,y,z,psi=3.64,x0=24.2,a0=-197.06): c,t=np.cos(np.radians(psi)),np.sin(np.radians(psi)); return np.array([x0+(s-x0)*c+z*t,y,a0+(s-x0)*t-z*c])
cr=lambda x,y:((x-1282)/3.193+575,(y-528)/3.193+643)      # recadrage n330kt_ml_av -> n330kt_ml
k,C=F.contour("cabine"); P=np.asarray(k.point(C)); av=P[P[:,2]>-199]; av=av[np.argsort(av[:,1])]; av=av[av[:,1]>-12]; yy=np.linspace(-10,31,83); BORD=np.stack([np.interp(yy,av[:,1],av[:,0]),yy,np.interp(yy,av[:,1],av[:,2])],1)
UB=np.array([(636.7,20),(608,60),(583,100),(563,140),(548,180),(536,220),(526,260),(517,300),(510.7,340),(504,380),(499,420),(494,460),(490,500),(486,540),(482,580),(478.9,634),(472.6,759.5),(474.8,884.8)])
T=np.array([np.cos(np.radians(34.1)),-np.sin(np.radians(34.1))]); A0=np.array([25.65,8.75]); s_=A0+6.33*T
PT={"S":(H(*s_,.49),cr(455,981),1.5),"racine":(H(*A0,0),cr(975,558),4.),"R1":(np.array([-22.7,20.75,-158.95]),(1177,316),9.),"R2":(np.array([-22.7,20.05,-182.95]),(1460,300),9.)}
def bordres(q):
    B=proj(q,BORD); o=[]
    for u in UB:
        d=B-u; i=int(np.argmin((d**2).sum(1))); i=min(max(i,0),len(B)-2); best=9e9
        for j in (max(i-1,0),i):
            a,b=B[j],B[j+1]; t=b-a; l=np.hypot(*t); e=((u-a)[0]*t[1]-(u-a)[1]*t[0])/l; best=e if abs(e)<abs(best) else best
        o.append(best)
    return np.array(o)
def tubebas(q):      # bord bas du tube, a deux points
    o=[]
    for u in (cr(0,1362),cr(300,1132)):
        a,b=proj(q,[H(*(A0+8*T),0),H(*(A0+14*T),0)]); t=(b-a)/np.hypot(*(b-a)); n=np.array([-t[1],t[0]]); n=n if n[1]>0 else -n; e=(np.array(u)-a)@n; ech=np.hypot(*(b-a))/6.; o.append(e-.492*ech)
    return np.array(o)
def res(q,f0=1600,sf=900,sauf=()): 
    r=[bordres(q)/2.5,tubebas(q)/2.,((q[7]-950)/8,(q[8]-622)/20,(q[6]-f0)/sf)]
    for n,(X,u,w) in PT.items():
        if n not in sauf: r.append((proj(q,X)[0]-u)/w)
    return np.concatenate([np.ravel(x) for x in r])
if __name__=="__main__":
    best=None
    for az,d,el in itertools.product((-.9,-.6,-.3,0,.3),(40,70,110),(0,.15,-.15)):
        c=np.array([15,12,-190.]); f=np.array([-np.cos(el)*np.cos(az),np.sin(el),np.cos(el)*np.sin(az)])
        # visee vers l'avant : angle mesure depuis -x vers +a
        for a2 in (az+1.2,):
            f=np.array([-np.cos(el)*np.cos(a2),np.sin(el),np.cos(el)*np.sin(a2)]); q0=np.r_[c-f*d,a2,el,0,1600,950,622]
            try: r=least_squares(res,q0,loss="soft_l1",max_nfev=400,x_scale=np.r_[10,10,10,.1,.1,.1,300,30,30])
            except Exception as x: continue
            if best is None or r.cost<best.cost: best=r
    q=best.x; np.save("cam_kt.npy",q); print("cout %.2f"%best.cost,"camera",np.round(q[:3],1),"az %.1f el %.1f roulis %.1f f %.0f centre %.0f %.0f"%(*np.degrees(q[3:6]),*q[6:])); print("bord",np.round(bordres(q),1)); print("tube bas",np.round(tubebas(q),1)); print({n:np.round(proj(q,X)[0]-u,1).tolist() for n,(X,u,w) in PT.items()})
