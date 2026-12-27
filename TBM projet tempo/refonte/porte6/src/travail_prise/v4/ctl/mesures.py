exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v4/ctl/commun.py").read())
import pieces6_porte as M, pieces6_prise as PR
H=pickle.load(open(C+"haut.pkl","rb")); V,F=H["P"],H["F"]
cm=M.vitre_poignee(); mo=K.ebrasement("vitre_porte6",12.0,bord_mm=9.0,rangs=11,pas_mm=24,tendre=False); OV=mo.V; OF=mo.triangles()
def segdist(P,S):
    a=S[:,0]; u_=S[:,1]-a; L=(u_*u_).sum(1)+1e-12
    t=np.clip(((P[:,None]-a[None])*u_[None]).sum(2)/L,0,1); return np.linalg.norm(a[None]+t[...,None]*u_[None]-P[:,None],axis=2).min(1)
def ech(S,pas=.4):
    L=[]
    for a,b in S:
        n=max(2,int(np.linalg.norm(b-a)/pas)+1); L.append(a+(b-a)*np.linspace(0,1,n)[:,None])
    return np.concatenate(L)
xs=np.arange(286,540.1,2.0); res=[]
for x0 in xs:
    S,_=coupe(V,F,x0,(-2,70,-4,65)); O,_=coupe(OV,OF,x0,(-2,70,-4,65))
    P=ech(S); P=P[(P[:,0]>0.3)&(P[:,1]>0.3)&(P[:,0]<70)]; d=segdist(P,O)
    # signe : + si le point est du cote de la fenetre (w plus grand) que la coupe ordinaire a la meme profondeur
    Oe=ech(O,.2); Oe=Oe[np.argsort(Oe[:,1])]; wo=np.interp(P[:,1],Oe[:,1],Oe[:,0]); sg=np.where(P[:,0]>wo,1,-1); sd=d*sg
    i=int(np.argmax(sd)); res.append((x0,sd[i],P[i,0],P[i,1],P[:,0].max(),Oe[:,0].max()))
res=np.array(res)
e=res[:,1]; emax=e.max(); print("SAILLIE max sur l'ebrasement ordinaire (distance normale) : %.1f mm a x=%.0f"%(emax,res[e.argmax(),0]))
print("saillie en w (largeur, au meme z) au plus : ",end="")
w_=[]
for x0 in (380,400,414,430):
    S,_=coupe(V,F,x0,(-2,70,-4,65)); O,_=coupe(OV,OF,x0,(-2,70,-4,65)); P=ech(S); P=P[(P[:,1]>0)&(P[:,0]>0)]; Oe=ech(O,.2); Oe=Oe[np.argsort(Oe[:,1])]; D=P[:,0]-np.interp(P[:,1],Oe[:,1],Oe[:,0]); w_.append((x0,round(float(D.max()),1),round(float(P[D.argmax(),1]),1)))
print(w_)
def long_(s):
    g=e>s*emax; xx=xs[g]; return xx.min(),xx.max(),xx.max()-xx.min()+2
print("longueur a 5 %% : %.0f..%.0f = %.0f mm ; a mi-hauteur : %.0f..%.0f = %.0f mm ; a 80 %% : %.0f mm"%(*long_(.05),*long_(.5),long_(.8)[2]))
print("profil saillie x:e  ", " ".join("%d:%.1f"%(a,b) for a,b in zip(xs[::5],e[::5])))
# montee haut / bas
xm=xs[e.argmax()]; h=xs[(e>.95*emax)]; print("plateau >95 %% : %.0f..%.0f ; bout bas (5->95 %%) %.0f mm ; bout haut (95->5 %%) %.0f mm"%(h.min(),h.max(),h.min()-long_(.05)[0],long_(.05)[1]-h.max()))
# largeur du montant (face cabine) : etendue de la coupe du cote -w
for x0 in (360,414,470):
    S,_=coupe(V,F,x0,(-110,3,-20,8)); 
    P=S.reshape(-1,2); print("x",x0,"face cabine : w de %.1f a 0 mm (garniture haute seule)"%P[:,0].min())
# cote glace : profondeur de la face int. de la glace
for x0 in (414,):
    S,_=coupe(V,F,x0,(-2,70,-4,80)); P=S.reshape(-1,2); print("z max ebrasement %.1f mm"%P[:,1].max())
    Pp,t,Wd,Mm=repere(x0)
    pts=np.array([Pp+(Wd*w-Mm*z)/IN for w,z in ((10,50),(30,50))]); q,d=K.vers_carte(pts,"X"); print("profondeur de la face int. de glace sous la face cabine (w=10,30) :", (50+(d-9.2)*np.sign(1)).round(1) if d.mean()>9.2 else d.round(1), "d sous peau ext", d.round(1))
np.save(C+"saillie.npy",res)
