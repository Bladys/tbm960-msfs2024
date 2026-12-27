exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_1/commun.py").read())
G=pickle.load(open(C+"geo.pkl","rb"))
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
P0,t_,Wd,Mm=repere(413.0)
if Wd@(cen-P0)<0: Wd=-Wd
mm=1/IN
EYE=np.array([0.32,0.566,-3.62])/.0254
def u_(v): return v/np.linalg.norm(v)
cams=dict(pilote=EYE, cabine=cen+u_(M)*700*mm, ouverte=cen+u_(M+np.array([0,.25,-.55]))*850*mm, ouverte_bas=cen+u_(M+np.array([0,-.55,-.4]))*800*mm)
xs=np.arange(270,571,4.0); edge=[repere(x) for x in xs]; E0=np.array([e[0] for e in edge])
# bord exterieur de la face cabine du montant : 68,6 mm du bord, cote oppose a la glace
E1=np.array([e[0]-e[2]*68.6/IN for e in edge])
for nom,E in cams.items():
    F=u_(cen-E); r=u_(np.cross(F,[0,1.,0])); up=np.cross(r,F)
    pr=lambda P: np.stack([((P-E)@r)/((P-E)@F),((P-E)@up)/((P-E)@F)],1)
    e0=pr(E0); ax=u_(e0[-1]-e0[0]); nv=np.array([-ax[1],ax[0]]); w=pr((cen+Wd*.5)[None])[0]-pr(cen[None])[0]
    if nv@w<0: nv=-nv
    e1=pr(E1); O=e0[0]; S=lambda q: ((q-O)@ax,(q-O)@nv)
    s0,n0=S(e0); s1,n1=S(e1)
    for lab,P in (("garniture seule",A),("garniture + joint",np.r_[A,J])):
        s,n=S(pr(P)); bins=np.linspace(s0[0],s0[-1],121); c=(bins[1:]+bins[:-1])/2; sil=np.full(len(c),np.nan); idx=np.digitize(s,bins)-1
        for k in range(len(c)):
            g=(idx==k); 
            if g.any(): sil[k]=n[g].max()
        xx=np.interp(c,s0,xs)          # abscisse le long du montant
        rel=sil-np.interp(c,s0,n0)
        out=(((xx>285)&(xx<322))|((xx>495)&(xx<545)))&np.isfinite(rel)
        base=np.polyval(np.polyfit(xx[out],rel[out],1),xx)
        ex=(rel-base); g=(xx>322)&(xx<495)&np.isfinite(ex); i=np.flatnonzero(g)[np.argmax(ex[g])]
        larg=np.interp(xx[i],xs,n0-np.interp(s0,s1,n1))
        vis=larg+base[i]; vis_tot=larg+rel[i]
        Zd=np.linalg.norm(cen-E)*IN
        print("%-12s %-18s : bosse au-dela de la ligne droite %.1f mm (vus) a x=%.0f ; largeur visible du montant sans la bosse %.1f mm ; rapport %.0f %% de la largeur visible, %.0f %% de la face cabine"%(nom,lab,ex[i]*Zd,xx[i],vis*Zd,100*ex[i]/vis,100*ex[i]/larg))
