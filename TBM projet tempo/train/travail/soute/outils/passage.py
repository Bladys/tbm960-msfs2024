# volume balaye par la jambe, la fourche et le pneu pendant la rentree, pres de la cloison
import sys, math, numpy as np
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,SP+"/train/src"); sys.dont_write_bytecode=True
import cotes_train as K
def cyl(p,q,r,n=24,m=12,cap=True):
    p,q=np.array(p,float),np.array(q,float); d=(q-p)/np.linalg.norm(q-p); a=np.cross(d,[1,0,0] if abs(d[0])<.9 else [0,1,0]); a/=np.linalg.norm(a); b=np.cross(d,a); w=np.linspace(0,2*np.pi,n,False); P=[]
    for s in np.linspace(0,1,m): P.append(p+(q-p)*s+r*(np.cos(w)[:,None]*a+np.sin(w)[:,None]*b))
    if cap:
        for e in (p,q):
            for k in (.33,.66): P.append(e+k*r*(np.cos(w)[:,None]*a+np.sin(w)[:,None]*b))
    return np.concatenate(P)
COUL=np.concatenate([cyl((1.7,8.0,0),(3.3,8.3,.05),1.05),cyl((3.3,8.3,.05),(3.75,6.6,0),.95),cyl((3.75,6.6,0),(3.75,.8,0),.915),cyl((3.0,0,.286),(4.95,0,.286),1.1),cyl((0,7.8,0),(0,9.95,0),1.9),cyl((-1.88,8.875,2.47),(1.88,8.875,2.47),.55)])
JAMBE=np.concatenate([cyl((0,14.05,0),(0,29.1,0),2.1,24,30),cyl((-3.1,21.95,2.55),(1.45,21.95,2.55),1.28),cyl(K.GALET_T,np.array(K.GALET_T)+[.4,0,0],.5)])
w=np.linspace(0,2*np.pi,72,False); PN=np.concatenate([np.c_[np.full(72,x),K.AXE[1]+r*np.cos(w),K.AXE[2]+r*np.sin(w)] for x,r in ((-2.46,6.2),(2.46,6.2),(-2.1,6.94),(2.1,6.94),(0,6.94),(-1,6.94),(1,6.94),(2.46,5.),(-2.46,5.))])
TOUR=cyl((0,12.3,0),(0,14.05,0),1.95)
def H(P): return (K.T2H@np.c_[P,np.ones(len(P))].T).T
PH={"COULISSANT":H(COUL),"JAMBE":H(JAMBE),"ROUE":H(PN),"TOURNANT":H(TOUR)}
def nuage(kk):
    out=[]; lab=[]
    for k in kk:
        M=K.etat(k,None)
        for g,P in PH.items(): out.append((M[g]@P.T).T[:,:3]); lab+= [g]*len(P)
    return np.concatenate(out),np.array(lab)
if __name__=="__main__":
    np.set_printoptions(precision=2,suppress=True); print("detente",[round(K.detente_en_l_air(K.angle_jambe(k)),2) for k in (0,.05,.1,.2)])
    R,l=nuage([0.]); 
    for g in PH: P=R[l==g]; print(g,"rentre min",P.min(0),"max",P.max(0))
    A,la=nuage(np.linspace(0,1,81))
    for a0 in np.arange(-79,-70,1.):
        print("a %.0f"%a0,end="  ")
        for x0,x1 in ((-7,-5),(-5,-2.5),(-2.5,0),(0,1.5),(1.5,3),(3,4.7),(4.7,6.5)):
            m=(abs(A[:,2]-a0)<.5)&(A[:,0]>=x0)&(A[:,0]<x1); print("x[%.1f,%.1f] ymax %s"%(x0,x1,"%.1f"%A[m,1].max() if m.any() else "-"),end=" | ")
        print()
