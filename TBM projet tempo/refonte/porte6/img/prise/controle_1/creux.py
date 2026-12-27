exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_1/commun.py").read())
G=pickle.load(open(C+"geo.pkl","rb")); o=G["gele_pieces6_porte/PP_GARNITURE_HAUT"]; V,Tt=o["V"],o["T"]; CN=o["CN"][o["L"]]
root=np.load(C+"root.npy"); comp=[6679,6703]
tg=np.isin(root[Tt[:,0]],comp); T_=Tt[tg]; X=V[T_]*IN; N=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0])/2
s=np.sign((N*CN[tg].mean(1)).sum(1)); print("triangles creux",len(T_),"; sens contraire aux normales:",int((s<0).sum()))
va=N.sum(0); aire=np.linalg.norm(va); no=va/aire; print("ouverture : aire projetee %.0f mm2, normale moyenne (H: x gauche, y haut, a avant) %s ; aire developpee %.0f"%(aire,no.round(3),np.linalg.norm(N,axis=1).sum()))
# bord (boucle) du creux
key=np.round(V*IN/2e-3).astype(np.int64); u_,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); F=inv[T_]
import collections
E=collections.Counter()
for f in F.tolist():
    for k in range(3):
        a,b=f[k],f[(k+1)%3]
        if a!=b: E[(min(a,b),max(a,b))]+=1
bv=sorted({i for k,c in E.items() if c==1 for i in k}); P=np.zeros((len(u_),3)); P[inv]=V*IN; R=P[bv]
c=R.mean(0); U,S,Vt=np.linalg.svd(R-c); ax_l,ax_w,nn=Vt; nn=nn*np.sign(nn@no)
L=(R-c)@ax_l; Wq=(R-c)@ax_w; W_=V[np.unique(T_)]*IN
print("bord : %d points ; longueur %.1f x largeur %.1f mm (au depart de l'arrondi) ; ecart au plan %.1f mm ; profondeur max sous le plan du bord %.1f mm"%(len(R),np.ptp(L),np.ptp(Wq),np.abs((R-c)@nn).max(),(-(W_-c)@nn).max()))
cen=c/IN
q,d=K.vers_carte(cen[None]); M=K.normale(q)[0]; qx,dx=K.vers_carte(cen[None],"X"); Ng=-K.normale(qx,K._CX)[0]
ang=lambda a,b: float(np.degrees(np.arccos(np.clip(a@b,-1,1))))
for nom,v in (("normale du plan du bord",nn),("normale moyenne (aire vectorielle)",no)):
    print("%s : %.1f deg de la normale cabine (90 = de cote, 180 = droit vers la glace) ; %.1f deg de la direction de la glace (dehors) ; soit %.1f deg tourne vers la glace"%(nom,ang(v,M),ang(v,Ng),ang(v,M)-90))
ex=(W_/IN); qs,e=K.vers_carte(ex); print("sous la face cabine : de %.1f a %.1f mm (creux)"%(-e.max(),-e.min()))
qg,eg=K.vers_carte(ex,"X"); print("du creux a la face interieure de la glace (9,2 sous la peau) : mini %.1f mm"%(np.abs(eg).min()-9.2))
# fond : points les plus profonds
dp=-(W_-c)@nn; fd=W_[dp>dp.max()-1]; qs,e=K.vers_carte(fd/IN); qg,eg=K.vers_carte(fd/IN,"X"); print("FOND : a %.1f..%.1f mm de la face cabine ; a %.1f..%.1f mm de la face int. de la glace"%(-e.max(),-e.min(),eg.min()-9.2,eg.max()-9.2))
np.save(C+"rim.npy",R/IN); pickle.dump(dict(c=cen,nn=nn,ax_l=ax_l,ax_w=ax_w,M=M,Ng=Ng,tg=tg),open(C+"creux.pkl","wb"))
# paroi : du creux (profond) au reste de la garniture
def pt(P,A,B,Cc):
    ab,ac=B-A,Cc-A; res=np.full(len(P),9e9)
    n=np.cross(ab,ac); n2=(n*n).sum(1)+1e-20
    for k in range(0,len(P),40):
        p=P[k:k+40][:,None]; ap=p-A
        w=(np.cross(ab,ap)*n).sum(2)/n2; v_=(np.cross(ap,ac)*n).sum(2)/n2; inside=(w>=0)&(v_>=0)&(w+v_<=1)
        dpl=np.abs((ap*n).sum(2))/np.sqrt(n2)
        def seg(a,b):
            e=b-a; t=np.clip(((p-a)*e).sum(2)/((e*e).sum(1)+1e-20),0,1); return np.linalg.norm(a+t[...,None]*e-p,axis=2)
        d=np.where(inside,dpl,np.minimum(np.minimum(seg(A,B),seg(B,Cc)),seg(Cc,A)))
        res[k:k+40]=d.min(1)
    return res
rest=V[Tt[~tg]]*IN; g=np.linalg.norm(rest.mean(1)-c,axis=1)<90; rest=rest[g]
deep=W_[dp>5]; D=pt(deep[::2],rest[:,0],rest[:,1],rest[:,2]); print("paroi la plus mince (creux a plus de 5 mm de profondeur -> autre face de la garniture) : %.1f mm"%D.min())
# position le long du bord oblique
ls=np.linspace(0,c0.longueur_mm,6000); Pc=K.point(c0.a(ls)); i=np.linalg.norm(Pc-cen,axis=1).argmin(); print("milieu du creux : abscisse x = %.0f mm sur vitre_porte"%ls[i])
