import pickle as _p; ANN,FON,SURF=_p.load(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v4/c2/ids.pkl","rb"))
import pickle,sys,numpy as np
sys.dont_write_bytecode=True; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src")
import peau as K
IN=25.4; D=T+"refonte/porte6/src/travail_prise/v4/c2/"
A=pickle.load(open(D+"neuf.pkl","rb")); tp=pickle.load(open(D+"topo.pkl","rb"))
H=lambda v: np.stack([v[:,0],v[:,2],-v[:,1]],1)/0.0254
g=A["PP_GARNITURE_HAUT"]; V=H(g["v"]); t=g["t"]; C=tp["C"]; W=tp["W"]
import collections
def bords(mask):
    E=collections.Counter()
    for a,b,c in W[t[mask]]:
        for x,y in ((a,b),(b,c),(c,a)): E[(min(x,y),max(x,y))]+=1
    adj=collections.defaultdict(list)
    for (a,b),n in E.items():
        if n==1: adj[a].append(b); adj[b].append(a)
    out=[];seen=set()
    for s in adj:
        if s in seen: continue
        L=[s];seen.add(s);cur=s
        while True:
            nx=[y for y in adj[cur] if y not in seen]
            if not nx: break
            cur=nx[0];L.append(cur);seen.add(cur)
        out.append(V[L])
    return out
an=C==ANN; fo=C==FON
ls=bords(an); lg=[np.linalg.norm(np.diff(np.r_[l,l[:1]],axis=0),axis=1).sum()*IN for l in ls]
rim=ls[int(np.argmax(lg))]; print("bords de l'anneau (mm)",[round(x) for x in lg])
# vecteur-aire de l'ouverture (independant de l'interieur)
va=0.5*np.cross(rim,np.roll(rim,-1,axis=0)).sum(0)
cr=V[t[an|fo]].reshape(-1,3); c0=rim.mean(0)
if (cr.mean(0)-c0)@va>0: va=-va
area=np.linalg.norm(va); no=va/area
q,e=K.vers_carte(c0[None]); Mc=K.normale(q)[0]
# direction dans S vers le milieu de la glace
v=K.verre("vitre_porte"); l=v.stations(10); P=K.exterieur(v.a(l),6); Wg=P.mean(0)-c0; 
U,Sg,Vt=np.linalg.svd(rim-c0); ax=Vt[0]; ax*=np.sign(ax[1]); 
Wg-= (Wg@Mc)*Mc; Wg-=(Wg@ax)*ax; Wg/=np.linalg.norm(Wg)
ang=lambda a,b: np.degrees(np.arccos(np.clip(a@b,-1,1)))
print("centre du creux H",c0.round(2),"axe long",ax.round(3))
print("normale de l'ouverture (H: x gauche,y haut,a nez)",no.round(3),"aire projetee mm2",round(area*IN*IN))
print("angle ouverture / normale cabine M : %.1f deg (90 = de cote, 180 = droit vers la glace)"%ang(no,Mc))
print("angle ouverture / W (vers le milieu de la glace, dans S) : %.1f ; / normale glace vers dehors (-M) : %.1f"%(ang(no,Wg),ang(no,-Mc)))
# plan moyen, longueur largeur profondeur
nb=Vt[2]; nb*=np.sign(nb@no); ay=np.cross(nb,ax)
a=(rim-c0)@ax*IN; b=(rim-c0)@ay*IN
print("contour du creux : longueur %.1f largeur %.1f mm ; ecart au plan moyen %.2f mm"%(np.ptp(a),np.ptp(b),np.ptp((rim-c0)@nb)*IN))
print("profondeur sous le plan du contour : %.1f mm (suivant la normale)"%(-((cr-c0)@nb).min()*IN))
# face cabine et glace
q,e=K.vers_carte(cr); print("creux : hauteur sur S (e, mm) max %.1f min %.1f -> matiere sous la face cabine %.1f mm"%(e.max(),e.min(),-e.max()))
q2,x2=K.vers_carte(cr,"X"); print("creux : profondeur depuis la tole exterieure (mm) min %.1f -> a la face interieure de la glace (9,2) %.1f mm"%(np.abs(x2).min(),np.abs(x2).min()-9.2))
fv=V[t[fo]].reshape(-1,3); qf,ef=K.vers_carte(fv); qf2,xf=K.vers_carte(fv,"X")
print("fond : derriere la face cabine %.1f a %.1f mm ; depuis la face interieure de la glace %.1f a %.1f mm"%(-ef.max(),-ef.min(),np.abs(xf).min()-9.2,np.abs(xf).max()-9.2))
pickle.dump(dict(c0=c0,ax=ax,Mc=Mc,Wg=Wg,no=no,rim=rim),open(D+"rep.pkl","wb"))
