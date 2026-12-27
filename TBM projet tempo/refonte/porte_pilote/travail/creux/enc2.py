exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
import mouvement_fus as MV
P.trous_(); z=np.load("haut_m.npz"); V,T=z["V"],z["T"]; Pm=np.array(MV.etat(pilote=1.0)["PORTE_PILOTE"]); B=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1); nn=lambda v:v/np.linalg.norm(v)
o,c=np.array([8.,14,-122]),np.array([23,13,-116.5]); zz=nn(B(Pm[:3,:3]@(o-c))); x=nn(np.cross([0,0,1.],zz)); y=np.cross(zz,x); O_=B((Pm@np.r_[o,1])[:3]); f=600/math.tan(20*RAD)
W=B(V@Pm[:3,:3].T+Pm[:3,3])-O_; px=np.c_[600+f*(W@x)/-(W@zz),400-f*(W@y)/-(W@zz)]
r=REL(V); k=(px[:,0]>640)&(px[:,0]<710)&(px[:,1]>270)&(px[:,1]<370)&(r[2]<-2.2)
q=T[k[T].any(1)]; E={}
for t in q:
    for a,b in ((0,1),(1,2),(2,0)): E[tuple(sorted((t[a],t[b])))]=1
S=[]
for yy in range(290,350,3):
    m=None
    for a,b in E:
        pa,pb=px[a],px[b]
        if (pa[1]-yy)*(pb[1]-yy)<0:
            w=(yy-pa[1])/(pb[1]-pa[1]); xx=pa[0]+w*(pb[0]-pa[0])
            if m is None or xx>m[0]: m=(xx,a,b,w)
    if m: p=V[m[1]]+m[3]*(V[m[2]]-V[m[1]]); rr=REL(p[None])[:,0]; print("y %d x %.1f arete %d-%d d %.2f/%.2f a %.2f/%.2f y %.2f/%.2f f au milieu %.3f"%(yy,m[0],m[1],m[2],r[2][m[1]],r[2][m[2]],V[m[1],2],V[m[2],2],V[m[1],1],V[m[2],1],f_haut(((V[m[1]]+V[m[2]])/2)[None])[0]))
