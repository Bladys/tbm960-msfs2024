from m import *
def tris_of(o):
    P=mm(o["V"]); T_=[]
    for f in o["F"]:
        for k in range(1,len(f)-1): T_.append((f[0],f[k],f[k+1]))
    return P,np.array(T_)
def cp_all(p,P,Tr):
    # distance d'un point a tous les triangles (Ericson, vectorise)
    a_=P[Tr[:,0]];b_=P[Tr[:,1]];c_=P[Tr[:,2]];ab=b_-a_;ac=c_-a_;ap=p-a_
    n=np.cross(ab,ac);nn=(n*n).sum(1);nn=np.where(nn<1e-12,1,nn)
    d00=(ab*ab).sum(1);d01=(ab*ac).sum(1);d11=(ac*ac).sum(1);d20=(ap*ab).sum(1);d21=(ap*ac).sum(1);den=d00*d11-d01*d01;den=np.where(np.abs(den)<1e-12,1,den)
    v=(d11*d20-d01*d21)/den;w=(d00*d21-d01*d20)/den;inside=(v>=0)&(w>=0)&(v+w<=1)
    pl=np.abs((ap*n).sum(1))/np.sqrt(nn)
    def seg(x,y):
        e=y-x;t=np.clip(((p-x)*e).sum(1)/np.maximum((e*e).sum(1),1e-12),0,1);return np.linalg.norm(p-(x+e*t[:,None]),axis=1)
    ds=np.minimum(np.minimum(seg(a_,b_),seg(b_,c_)),seg(c_,a_))
    return np.where(inside,pl,ds)
g=a["PP_GARNITURE_HAUT"];Pg,Tg=tris_of(g)
e=a["PP_ETIQUETTE_PRISE"];Pe,Te=tris_of(e)
cn=np.cross(Pg[Tg[:,1]]-Pg[Tg[:,0]],Pg[Tg[:,2]]-Pg[Tg[:,0]]);
def sample(P,Tr,n=12):
    out=[];nn=[]
    for t in Tr:
        A,B_,C_=P[t]; nr=np.cross(B_-A,C_-A); nr/=max(np.linalg.norm(nr),1e-12)
        for i in range(n+1):
            for j in range(n+1-i): out.append(A+(B_-A)*i/n+(C_-A)*j/n); nn.append(nr)
    return np.array(out),np.array(nn)
S,Sn=sample(Pe,Te,8)
# signe : devant (+) ou derriere (-) la garniture suivant la normale de l'etiquette
V0=Pg[Tg[:,0]];E1=Pg[Tg[:,1]]-V0;E2=Pg[Tg[:,2]]-V0
def signed(p,d):
    pv=np.cross(d,E2);det=(E1*pv).sum(1);ok=np.abs(det)>1e-9;inv=np.where(ok,1/np.where(ok,det,1),0);tv=p-V0;u=(tv*pv).sum(1)*inv;q=np.cross(tv,E1);v=(q@d)*inv;t=(E2*q).sum(1)*inv
    h=ok&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(np.abs(t)<8)
    if not h.any(): return np.nan
    tt=t[h]; return -tt[np.argmin(np.abs(tt))]
s=np.array([signed(p,d) for p,d in zip(S,Sn)])
print("etiquette : %d points ; hauteur au-dessus de la garniture (mm, suivant sa normale) min %.3f med %.3f max %.3f ; sans garniture dessous %d"%(len(S),np.nanmin(s),np.nanmedian(s),np.nanmax(s),np.isnan(s).sum()))
print("  sous 0.3 mm : %d (%.0f %%), sous 0.2 : %d, negatifs : %d"%((s<.3).sum(),100*(s<.3).mean(),(s<.2).sum(),(s<0).sum()))
# voisins : joint de glace et autres
for n,o in list(a.items())+list(b.items()):
    if n in ("PP_ETIQUETTE_PRISE","PP_GARNITURE_HAUT"): continue
    P,Tr=tris_of(o)
    if not len(Tr): continue
    c=Pe.mean(0)
    if np.linalg.norm(P-c,axis=1).min()>80: continue
    dm=min(cp_all(p,P,Tr).min() for p in S[::6]); print("  distance etiquette -> %s : %.2f mm"%(n,dm))
# bouche et pointe
ax=pickle.load(open(D+"axes.pkl","rb"));c=ax["c"];ea=ax["ea"]
ec=Pe.mean(0);print("centre etiquette - centre creux : le long du montant %.1f mm, ecart total %.1f"%((ec-c)@ea,np.linalg.norm(ec-c)))
print("faces",len(e["F"]),"etendue le long du montant %.1f"%np.ptp(Pe@ea),"mats",e["mats"])
U=e["uv"]; 
# sens de lecture : gradient des UV
F=e["F"];L=e["loops"]; Gu=[];Gv=[];Nn=[]
for f,l in zip(F,L):
    X=Pe[f[:3]];u=U[l[:3]];dX=np.stack([X[1]-X[0],X[2]-X[0]]);du=np.stack([u[1]-u[0],u[2]-u[0]])
    if abs(np.linalg.det(du))<1e-9: continue
    J=np.linalg.solve(du,dX);Gu.append(J[0]);Gv.append(J[1]);Nn.append(np.cross(dX[0],dX[1]))
gu=np.mean(Gu,0);gv=np.mean(Gv,0);nf=np.sum(Nn,0);nf/=np.linalg.norm(nf)
print("largeur image ~%.1f mm, hauteur ~%.1f mm"%(np.linalg.norm(gu),np.linalg.norm(gv)))
print("chiralite (u x v . normale face, >0 = a l'endroit) : %.2f"%(np.cross(gu,gv)@nf/np.linalg.norm(gu)/np.linalg.norm(gv)))
print("haut de l'image . axe montant = %.2f (haut des lettres vers le haut du montant)"%(gv@ea/np.linalg.norm(gv)))
eye=np.array([.32,.566,-3.62])/.0254*25.4
print("normale etiquette . direction oeil = %.2f"%(nf@((eye-ec)/np.linalg.norm(eye-ec))))
