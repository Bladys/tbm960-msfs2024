import json, sys, numpy as np
sys.path[:0]=[sys.argv[1],sys.argv[1]+"/.."]
import cotes_fuselage as F
P1=F.matrice(*F.AXES["PORTE_PILOTE"]); z=np.load("../outils/cameras/c330.npz"); Rf=z["R"]@P1[:3,:3].T; of=P1[:3,:3]@z["pos"]+P1[:3,3]; f,cx,cy=(float(z[k]) for k in("f","cx","cy"))
v=np.load("cam_xf.npy")
def r330(u,w): d=np.array([(u-cx)/f,(w-cy)/f,1.])@Rf; return of,d/np.linalg.norm(d)
def rxf(u,w):
    o,yaw,pit,rol,g=v[:3],v[3],v[4],v[5],v[6]; a=np.array([np.sin(yaw)*np.cos(pit),np.sin(pit),np.cos(yaw)*np.cos(pit)]); r=np.cross(a,(0,1.,0)); r/=np.linalg.norm(r); up=np.cross(r,a); c_,s_=np.cos(rol),np.sin(rol); r,up=r*c_+up*s_,up*c_-r*s_
    d=a+r*(u-v[7])/g-up*(w-v[8])/g; return o,d/np.linalg.norm(d)
def tri(A,B):
    (o1,d1),(o2,d2)=A,B; n=np.linalg.lstsq(np.stack([d1,-d2],1),o2-o1,rcond=None)[0]; p,q=o1+n[0]*d1,o2+n[1]*d2; return (p+q)/2,np.linalg.norm(p-q)
C={k:np.array(x) for k,x in json.load(open("xf_points.json"))["courbes"].items()}; s=C["s"]
def ed(P):   # coordonnees (e,d) locales pres du montant
    N=C["N"]; W=C["W"]; B=C["peau"]; best=None
    for i in range(len(s)):
        M=np.stack([W[i],N[i],np.cross(W[i],N[i])],1); q=np.linalg.solve(M,P-B[i])
        if best is None or abs(q[2])<best[0]: best=(abs(q[2]),s[i],q[0],q[1])
    return np.round(best[1:],2)
for nom,a,b in (("coin blanc bas",(857.5,849),(482,1515)),("coin blanc bas ext",(660+390*.369,480+1000*.369),(298,1550)),("platine haut",(660+375*.369,480+990*.369),(285,1557)),("trou cordon",(660+465*.369,480+1093*.369),(340,1610)),("platine bas",(660+390*.369,480+1225*.369),(290,1688))):
    P,e=tri(r330(*a),rxf(*b)); print(nom,np.round(P,2),"ecart",round(e,2),"s,e,d",ed(P))
print("oeil 330",of.round(1),"xf",v[:3].round(1))
# bord cabine : lieu des points sur le rayon XF, en (s,e,d)
for u,w in ((365,1000),(395,1150),(430,1300),(460,1420),(482,1515),(520,1700),(560,1860)):
    o,d=rxf(u,w); L=[]
    for x in (23.0,22.75,22.5,22.25,22.0,21.75,21.5): t=(x-o[0])/d[0]; L.append(tuple(ed(o+t*d).tolist()))
    print((u,w),L)
i=[int(np.abs(s-q).argmin()) for q in (100,103,106,109,112,115,118)]
print("---- bague")
sec=lambda d6,d5,d4,d3:np.array([(-.16,-2.45),(-.26,d3),(-.32,d4),(-.14,d5),(.23,d6)])
o,d=rxf(432,1580); B=C["peau"]; 
for i in range(len(s)):
    if not 109.5<=s[i]<=111.5: continue
    G=sec(-4.29,-3.75,-3.15,-2.81); 
    P=np.array([B[i]+0*0 for _ in G]);
    for k,(e,dd) in enumerate(G): P[k]=B[i]+e*C["W"][i]+(-dd)*(-C["N"][i])
    q=np.concatenate([P[a]+(P[a+1]-P[a])*np.linspace(0,1,20)[:,None] for a in range(4)]); dl=np.concatenate([G[a]+(G[a+1]-G[a])*np.linspace(0,1,20)[:,None] for a in range(4)])
    t=(q-o)@d; m=np.linalg.norm(o+t[:,None]*d-q,axis=1); j=m.argmin(); print(s[i],round(m[j],2),dl[j].round(2),q[j].round(2))
