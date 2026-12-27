exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v3/ctl/commun.py").read())
G=pickle.load(open(W_+"img/prise/controle_1/geo.pkl","rb"))
_h=pickle.load(open(C+"haut.pkl","rb")); G["gele_pieces6_porte/PP_GARNITURE_HAUT"]=dict(V=_h["P"],T=_h["F"])
def pts(n):
    o=G["gele_pieces6_porte/"+n]; V,F=o["V"],o["T"]; R=[]
    for x in np.arange(268,573,1.5):
        S,_=coupe(V,F,x,(-8,75,-10,70))
        if len(S)==0: continue
        m=(np.abs(S[...,0]-30)<48).all(1)&(np.abs(S[...,1]-28)<45).all(1); S=S[m]
        q=(S[:,None,0]+(S[:,1]-S[:,0])[:,None]*np.linspace(0,1,8)[None,:,None]).reshape(-1,2)
        P,t_,Wd,Mm=repere(x); R.append(P+(q[:,:1]*Wd-q[:,1:]*Mm)/IN)
    return np.concatenate(R)
A=pts("PP_GARNITURE_HAUT"); J=pts("PP_JOINT_GLACE")
D=pickle.load(open(C+"creux.pkl","rb")); cen=D["c"]; M=D["M"]
P0,t_,Wd,Mm=repere(390.0)
if Wd@(cen-P0)<0: Wd=-Wd
mm=1/IN
EYE=np.array([0.32,0.566,-3.62])/.0254
def u_(v): return v/np.linalg.norm(v)
cams=dict(pilote=EYE, cabine=cen+u_(M)*700*mm, ouverte=cen+u_(M+np.array([0,.25,-.55]))*850*mm, ouverte_bas=cen+u_(M+np.array([0,-.55,-.4]))*800*mm)

VU=cams
exec(open(W_+'src/travail_prise/v3/vues.py').read().split('if __name__')[0]); cams=dict(VU,seat55=CAM['pilote55'],photo_d=CAM['d'],photo_f=CAM['f'],photo_g=CAM['g']); IN=25.4; u_=u
import pieces6_porte as Mo
Mo.vitre_poignee(); Wd=repere(390.0)[2]; mo=K.ebrasement("vitre_porte6",12.0,bord_mm=9.0,rangs=11,pas_mm=24,tendre=False)
G["gele_pieces6_porte/ORD"]=dict(V=mo.V,T=mo.triangles()); A0=pts("ORD")
xs=np.arange(270,571,4.0); ed=[repere(x) for x in xs]; E0=np.array([e[0] for e in ed]); E1=np.array([e[0]-e[2]*68.6/IN for e in ed])
for nom,E in cams.items():
    F=u_(cen-E); r=u_(np.cross(F,[0,1.,0])); up=np.cross(r,F)
    pr=lambda P: np.stack([((P-E)@r)/((P-E)@F),((P-E)@up)/((P-E)@F)],1)
    e0=pr(E0); ax=u_(e0[-1]-e0[0]); nv=np.array([-ax[1],ax[0]]); w=pr((cen+Wd*.5)[None])[0]-pr(cen[None])[0]
    if nv@w<0: nv=-nv
    O=e0[0]; S=lambda q: ((q-O)@ax,(q-O)@nv); s0,n0=S(e0); s1,n1=S(pr(E1)); bins=np.linspace(s0[0],s0[-1],121); c=(bins[1:]+bins[:-1])/2; xx=np.interp(c,s0,xs); Zd=np.linalg.norm(cen-E)*IN
    def sil(P):
        s,n=S(pr(P)); idx=np.digitize(s,bins)-1; v=np.full(len(c),np.nan)
        for k in range(len(c)):
            g=idx==k
            if g.any(): v[k]=n[g].max()
        return v
    nu=sil(A0); av=sil(A); jo=sil(J); ex=av-nu; g=(xx>320)&(xx<500)&np.isfinite(ex); i=np.flatnonzero(g)[np.argmax(ex[g])]
    # au-dela de ce que le joint noir couvre deja
    exj=np.fmax(av,jo)-np.fmax(nu,jo); ij=np.flatnonzero(g)[np.nanargmax(exj[g])]
    larg=(np.fmax(nu,jo)-np.interp(c,s1,n1))
    print("%-12s saillie vue de la bosse (contre l'ebrasement sans bosse) %.1f mm ; au-dela du joint noir %.1f mm ; montant vu %.0f mm ; rapport %.0f %% puis %.0f %%"%(nom,ex[i]*Zd,max(exj[ij],0)*Zd,larg[ij]*Zd,100*ex[i]/larg[i],100*max(exj[ij],0)/larg[ij]))
