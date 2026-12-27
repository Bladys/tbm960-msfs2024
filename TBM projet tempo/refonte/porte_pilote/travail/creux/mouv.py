exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
import mouvement_fus as MV2; _n=P._n
es=np.linspace(0,1,401); Ms=[np.array(MV2.etat(pilote=e)["PORTE_PILOTE"]) for e in es]; print(Ms[40].round(3).tolist())
an=[math.degrees(math.acos(min(1,max(-1,(np.trace(m[:3,:3])-1)/2)))) for m in Ms]
D=np.load("coque.npz"); print([k for k in D.files if "PAROI_G" in k])
V,T=D["coque:COQ_PAROI_G|V"],D["coque:COQ_PAROI_G|T"]
# bord libre de la coque
E={}
Vr=V.round(3); u,inv=np.unique(Vr,axis=0,return_inverse=True); inv=inv.ravel(); T2=inv[T]
for t in T2:
    for a,b in ((0,1),(1,2),(2,0)): k=(min(t[a],t[b]),max(t[a],t[b])); E[k]=E.get(k,0)+1
B=np.array([k for k,n in E.items() if n==1]); P1=u[np.unique(B)]
for s in (62,66,70,71.5,72.5,74,80,86,92,95,99,103):
    q,w,_=au([s]); p0=K.point(q,0)[0]; pi=K.point(q,-2.0)[0]; nz=_n(p0-pi); ez=_n(K.point(q+w*.5,0)[0]-p0); ez=_n(ez-(ez@nz)*nz); t=np.cross(ez,nz); x=K.point(q+w*.1,-2.9)[0]; L=[]
    for a in (.5,1,2,4,8,15,30):
        i=int(np.searchsorted(an,a)); M=Ms[i]; y=np.array([x[0],x[1],x[2],1.0]); 
        z=(M@y)[:3]-x; L.append((round(an[i],1),round(float(z@ez),2),round(float(z@nz),2),round(float(z@t),2)))
    print(s,x.round(1),L)
