MV0=None
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
f=lambda Q: f_haut(Q,1)
for n,dd in (("PP_PENE_HAUT",.354),("PP_PENE_AV",.67)):
    v=MV.PENES[n]; p=np.array(v["p"]); nn=np.array(v["n"]); nn/=np.linalg.norm(nn); u=REL(p[None])[:,0]; k=K.normale(u[None,:2])[0]; q=p+k*dd; t=np.arange(-1.2,1.2,.005); g=f(q-t[:,None]*nn); i=np.nonzero(g<=0)[0][0]; pn=q-t[i]*nn; old=p+nn*v["bout"][1]; a=REL(np.array([p,pn])); 
    e0=REL(old[None])[3,0]; print(n,"p",np.round(pn,4),"glisse sur n %.3f"%(-t[i]),"d %.2f -> %.2f"%(a[2,0],a[2,1]),"e %.2f -> %.2f"%(a[3,0],a[3,1]),"bout z neuf %.3f"%(v["bout"][1]+t[i]))
R=trous_(); N=np.array([M[:3,2] for M in R["voyants"]]+[R["voyant_levier"][:3,2]]); print(np.round(N,3),[np.round(M[:3,3],2) for M in R["voyants"]+[R["voyant_levier"]]])
g=-.60; s=np.linalg.lstsq(N[:,:2],-N[:,2]*g,rcond=None)[0]; G=np.array([*s,g]); print("glisse",np.round(G,3),"ecarts normaux",np.round(N@G,3), "s,e",[ (round(abs_ex(M[:3,3]),1), round(float(REL(M[:3,3][None])[3,0]),2)) for M in R["voyants"]])
# la levre : bout, face, au milieu du montant
for s in (73.5,74.5,76,80,85,90,92,94,95):
    q,w,_=au([s]); o=[]
    for d in (-3.2,-3.0,-2.9,-2.75,-2.6,-2.4,-2.1):
        ee=np.arange(1.,-1.6,-.01); h=f_haut(K.point(q+ee[:,None]*w,d),1); k=np.nonzero(h<=0)[0]; o.append("%.2f"%ee[k[0]] if len(k) else "-")
    r=REL(K.point(q,-2.8)); print("s %.1f arete e %.2f p %.2f k %.2f | matiere jusqu'a e, d=-3.2,-3,-2.9,-2.75,-2.6,-2.4,-2.1 :"%(s,r[14,0]+.083,-r[15,0],r[16,0])," ".join(o))
