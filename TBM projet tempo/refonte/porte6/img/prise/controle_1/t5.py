from m import *
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,T+"refonte/porte6/src"); import peau as K, pieces6_prise as PR
o=a["PP_GARNITURE_HAUT"]; P,F=weld(o["V"],o["F"]); N,A,C=fn(P,F)
rim,S0,an,fo,*_=PR.creux(); Va=an.V*25.4; Vf=fo.V*25.4
from scipy.spatial import cKDTree
tr=cKDTree(P)
for n,V in (("anneau",Va),("fond",Vf)): d,i=tr.query(V); print(n,len(V),"ecart max mesh/module mm",round(float(d.max()),3))
m=len(S0); R=len(Va)//(m+1); ring=Va.reshape(R,m+1,3)[:,:m]
ids=set(tr.query(np.r_[Va,Vf])[1].tolist())
cf=[i for i,f in enumerate(F) if all(v in ids for v in f)]
print("faces du creux",len(cf),"rangs",R,"stations",m)
pickle.dump(dict(ring=ring,cf=cf,ids=ids),open(D+"creux.pkl","wb"))
# plan de l'ouverture (contour exterieur, rang 0)
M=ring[0]; c=M.mean(0); U,s,Vt=np.linalg.svd(M-c); ea,eb,nn=Vt
# vecteur aire du contour = normale moyenne de l'ouverture
av=sum(np.cross(M[k]-c,M[(k+1)%m]-c) for k in range(m))/2; av/=np.linalg.norm(av)
ff=ring[-1]
if (c-Va.reshape(R,m+1,3)[-1].mean(0))@av<0 and (c-Vf.mean(0))@av<0: av=-av
if (c-Vf.mean(0))@av<0: av=-av
q=K.vers_carte((c/25.4)[None])[0]; Sn=K.normale(q)[0]          # vers la cabine
qc,e=K.vers_carte((c/25.4)[None]); 
# direction de la glace : point de glace (face interieure) le plus proche
h,t=pickle.load(open(D+"glace.pkl","rb")); G=h*25.4
qg,eg=K.vers_carte(h); inner=(np.linalg.norm(h-K.exterieur(qg,0),axis=1)*25.4>8)
def closest_tri(p,V,Tt):
    best=1e9;bp=None
    for tt in Tt:
        a_,b_,c_=V[tt]
        ab=b_-a_;ac=c_-a_;ap=p-a_
        d1=ab@ap;d2=ac@ap
        if d1<=0 and d2<=0: x=a_
        else:
            bpv=p-b_;d3=ab@bpv;d4=ac@bpv
            if d3>=0 and d4<=d3: x=b_
            else:
                vc=d1*d4-d3*d2
                if vc<=0 and d1>=0 and d3<=0: x=a_+d1/(d1-d3)*ab
                else:
                    cp=p-c_;d5=ab@cp;d6=ac@cp
                    if d6>=0 and d5<=d6: x=c_
                    else:
                        vb=d5*d2-d1*d6
                        if vb<=0 and d2>=0 and d6<=0: x=a_+d2/(d2-d6)*ac
                        else:
                            va=d3*d6-d5*d4
                            if va<=0 and d4-d3>=0 and d5-d6>=0: x=b_+(d4-d3)/((d4-d3)+(d5-d6))*(c_-b_)
                            else:
                                den=1/(va+vb+vc); x=a_+ab*vb*den+ac*vc*den
        l=np.linalg.norm(p-x)
        if l<best: best=l;bp=x
    return best,bp
tin=[tt for tt in t if inner[tt].all()]
dg,pg=closest_tri(c,G,tin); vg=(pg-c)/np.linalg.norm(pg-c)
ang=lambda u,v: float(np.degrees(np.arccos(np.clip(u@v,-1,1))))
ext=-Sn   # normale de la peau vers le dehors = direction de la glace
print("centre ouverture H(po)",np.round(c/25.4,2),"normale ouverture (x gauche,y haut,a nez)",np.round(av,3))
print("angle ouverture / direction perpendiculaire a la glace (-normale S): %.1f deg"%ang(av,ext))
print("angle ouverture / point de glace le plus proche: %.1f deg, dist %.1f mm"%(ang(av,vg),dg))
print("angle ouverture / normale cabine: %.1f deg"%ang(av,Sn))
# oeil du pilote
eye=np.array([.32,.566,-3.62])/.0254*25.4
ve=(eye-c)/np.linalg.norm(eye-c); print("angle ouverture / oeil pilote %.1f deg (>90 = tournee le dos)"%ang(av,ve))
# dimensions
ax=M-c; L=ax@ea; W=ax@eb
print("bouche (rang 0) long %.1f larg %.1f"%(np.ptp(L),np.ptp(W)))
for j in range(R):
    X=ring[j]-c; print(" rang",j,"long %.1f larg %.1f"%(np.ptp(X@ea),np.ptp(X@eb)),"enf. moyen %.1f max %.1f"%(float((-(X@av)).mean()),float((-(X@av)).max())))
# profondeur : distance du fond sous la surface de bouche, le long de av
pm=np.stack([L,W],1)
def surfz(p2): 
    from scipy.interpolate import griddata
    return griddata(pm,(M-c)@av,p2,method="linear")
Xf=Vf-c; p2=np.stack([Xf@ea,Xf@eb],1); z=surfz(p2); dep=z-Xf@av
print("profondeur sous la surface tendue sur la bouche: max %.1f, med %.1f"%(np.nanmax(dep),np.nanmedian(dep)))
# distance du creux a la face cabine (S) et a la glace
V=np.r_[Va,Vf]; qv,ev=K.vers_carte(V/25.4)
print("creux : e de %.1f a %.1f mm ; matiere sous la face cabine (S) mini %.1f"%(ev.min(),ev.max(),-ev.max()))
dmin=min(closest_tri(p,G,tin)[0] for p in V[::3]); print("distance mini creux->face interieure de glace %.1f mm"%dmin)
floor=V[np.argmin(V@av)]; qq,ee=K.vers_carte(floor[None]/25.4); print("point le plus profond : sous S %.1f mm, glace %.1f mm"%(-ee[0],closest_tri(floor,G,tin)[0]))
# normale moyenne (aire) des faces du creux
sm=(N[cf]*A[cf][:,None]).sum(0); print("faces creux: normale aire-ponderee",np.round(sm/np.linalg.norm(sm),3),"angle avec ouverture %.1f"%min(ang(sm/np.linalg.norm(sm),av),180))
pickle.dump(dict(c=c,av=av,ea=ea,eb=eb),open(D+"axes.pkl","wb"))
