# rollPID avec moins d'aileron et plus d'inertie. eff = effet d'aileron par rapport au modele du 24/12 (x0,83 a x0,88 mesure le 25/12, x aileron_effectiveness, x centre adouci si l'ordre passe par la table)
import sys; sys.path.insert(0,"cockpit_d/pilote_auto"); import numpy as np, boucle as B
CAS=((120,3000),(160,8000),(200,10000),(266,10000),(170,28000)); r0=B.roulis
def entre(R,c,b): f=np.nonzero(abs(R[:,2]-c)>b)[0]; return R[f[-1],0] if len(f) else 0.
def essai(pid,eff,kx,vm=6.,am=4.,k=.9):
    B.roulis=lambda v,alt,kt=1.: (r0(v,alt)[0]/kx,r0(v,alt)[1]*eff/kx); T=[];D=[];O=[]
    for v,a in CAS:
        for p0,o,b in ((0,25,.03),(-25,25,.03),(14.6,0,.03)):
            R=B.vol_r(pid,float(o),40,v,a,ph0=float(p0),besoin=b,vm=vm,am=am,k=k); s=np.sign(o-p0); T.append(entre(R,o,1)); D.append(max(0,(s*(R[:,2]-o)).max())); O.append(np.ptp(R[-500:,2]))
    return max(T),np.mean(T),max(D),max(O)
print("rollPID, effet, inertie : temps au pire / moyen a +-1 deg, depassement maxi, tremblement final")
for n,eff,kx in (("copie 8",1.0,1.0),("D table non vue",.72,1.295),("D table vue",.72*.72,1.295),("D bas",.45,1.295),("C table vue",.72*.82,1.295)):
    for pid in ((2,.5,1),(3,.75,1.5),(3.5,.9,1.7),(4,1,2)): print("%-16s x%.2f"%(n,eff),pid,"  %.1f / %.1f s   %.2f deg   %.2f deg"%essai(pid,eff,kx))
