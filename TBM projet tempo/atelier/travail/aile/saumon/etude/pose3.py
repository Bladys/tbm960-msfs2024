# camera N2PD recalee sur les contours du module lui-meme, puis place des blocs
import sys; src=open(sys.argv[2]+"/leve2.py",encoding="utf-8").read(); exec(src[:src.index('if __name__')])
s_=open(sys.argv[2]+"/leve.py",encoding="utf-8").read(); i=s_.index("FEN=["); k=s_.index('if __name__'); exec(s_[i:k]); FENp=np.array(FEN,float)
D=json.load(open(sys.argv[2]+"/contours.json")); Fm=np.array(D["FEN"]); Cm=np.array(D["COUV"]); Vm=np.array(D["VB"]+D["VG"]); PT=lambda L: pt(np.asarray(L)[:,0],np.asarray(L)[:,1])
F3,C3,V3=PT(Fm),PT(Cm),PT(Vm)
boud=np.array([(300,626.7),(257,681),(229.5,745.7),(235.7,772),(252,798),(276,819.5),(314,836)]); vb=np.linspace(-6,6,121); B3=pt(np.full(121,230.73),vb)
def dcourbe(P,Q,ferme=False):
    """distance signee des points P (px) a la polyligne Q"""
    A=Q; B=np.roll(Q,-1,0); 
    if not ferme: A,B=A[:-1],B[:-1]
    d=B-A; t=np.clip(((P[:,None]-A)*d).sum(2)/np.maximum((d*d).sum(1),1e-9),0,1); X=A+t[...,None]*d; e=np.linalg.norm(P[:,None]-X,axis=2); j=e.argmin(1); r=np.arange(len(P)); n=np.stack([d[j,1],-d[j,0]],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); s=((P-X[r,j])*n).sum(1); return np.where(np.abs(s)>.7*e[r,j],s,e[r,j])
VI=np.array(VI,float); JIp,JEp=np.array(JI,float),np.array(JE,float)
def voisins(c): I=proj(c,V3,WN); return np.linalg.norm(VI[:,None]-I,axis=2).argmin(1)
asso=voisins(cN); print("vis associees",asso.tolist())
def res(c,det=False):
    r=[dcourbe(FENp,proj(c,F3,WN),True)/4,dcourbe(JIp,proj(c,C3,WN),True)/5,dcourbe(JEp,proj(c,C3,WN),True)/5,dcourbe(boud,proj(c,B3,WN))/5,((proj(c,V3[asso],WN)-VI)/8).ravel(),[(c[6]-8.07)/.5]]
    if det:
        for n,a,k in zip(("fenetre","joint int","joint ext","boudin","vis"),r,(4,5,5,5,8)): print("%-10s eff %.1f px  max %.1f px"%(n,np.sqrt((np.asarray(a)**2).mean())*k,np.abs(a).max()*k), np.round(np.asarray(a)*k,0).astype(int).tolist())
    return np.concatenate([np.ravel(a) for a in r])
print("--- camera de depart"); res(cN,True)
q=least_squares(res,cN,loss="soft_l1",x_scale=np.array([.01,.01,.01,1,1,1,.05]),max_nfev=400); c2=q.x; asso=voisins(c2); q=least_squares(res,c2,loss="soft_l1",x_scale=np.array([.01,.01,.01,1,1,1,.05]),max_nfev=400); c2=q.x
print("--- camera recalee",c2); res(c2,True); C=c2[3:6]; print("centre",C,"ech px/in a 238,-137 : %.1f"%(math.exp(c2[6])/((np.array([238,3.8,-137])-C)@Ro.from_rotvec(c2[:3]).as_matrix()[2])))
json.dump(dict(c=c2.tolist(),W=list(WN)),open(sys.argv[2]+"/n2pd_d.json","w"))
# profondeur signee
Q_=np.arange(228,256,.1); V_=np.arange(-14,14.01,.1); qq,vv=np.meshgrid(Q_,V_,indexing="ij"); PP=pt(qq,vv).reshape(-1,3); NN=nm(qq,vv).reshape(-1,3)
from scipy.spatial import cKDTree; KD=cKDTree(PP)
def prof(X): X=np.asarray(X,float).reshape(-1,3); d,i=KD.query(X,k=6); w=1/np.maximum(d,1e-6); return (((X[:,None]-PP[i])*NN[i]).sum(-1)*w).sum(1)/w.sum(1)
def Rphare(l,s,r=0):
    n=np.array([-math.sin(l)*math.cos(s),math.sin(s),math.cos(l)*math.cos(s)]); x=np.cross([0,1,0],n); x/=np.linalg.norm(x); y=np.cross(n,x); return np.stack([x*math.cos(r)+y*math.sin(r),-x*math.sin(r)+y*math.cos(r),n],1)
L,H,E=137.2*MM/2,82.5*MM/2,55.6*MM; e=.15
coins=np.array([(sx*(L-u),sy*(H-w),z) for sx in (-1,1) for sy in (-1,1) for u,w in ((e,0),(0,e)) for z in (0,-E)]+[(x,sy*H,z) for x in np.linspace(-L+e,L-e,7) for sy in (-1,1) for z in (0,-E*.5,-E)])
ph=np.array([(739,572.9),(827.6,561.4),(920,548),(759.5,786),(844.8,783.8),(937,775.7)]); Lp=phare_loc(VISP)
def poseP(p): return Rphare(*p[3:]),p[:3]
rad=math.radians
def rp(p,sg=1.0,libre=True): R,o=poseP(p); r=[((proj(c2,Lp@R.T+o,WN)-ph)/sg).ravel()]; r.append([(p[3]-rad(7))/rad(2.5),(p[4]+rad(2.5))/rad(1.0),(p[5]-rad(6.2))/rad(1.5)]); r.append(np.maximum(prof(coins@R.T+o)+.10,0)/(.05 if not libre else 1e9)); return np.concatenate(r)
p0=np.array([237.6,3.8,-137.0,rad(7),rad(-2.5),rad(6.2)])
for nom,sg,lb in (("libre",1.,True),("sous la peau",3.,False)):
    s=least_squares(rp,p0,args=(sg,lb),x_scale=[1,1,1,.05,.05,.05]); R,o=poseP(s.x); print("phare",nom,o,"lacet %.1f site %.1f roulis %.1f"%tuple(np.degrees(s.x[3:])),"ecart px",np.round((proj(c2,Lp@R.T+o,WN)-ph),1).tolist(),"marge %.2f"%prof(coins@R.T+o).max())
for x in (237.2,237.6,238.0,238.4,238.8):
    f=lambda p: np.r_[rp(np.r_[x,p],3.,False)]; s=least_squares(f,p0[1:],x_scale=[1,1,.05,.05,.05]); R,o=poseP(np.r_[x,s.x]); d_=proj(c2,Lp@R.T+o,WN)-ph; print("phare x impose",x,o,np.degrees(s.x[2:]),"ecart moyen px",d_.mean(0),"marge %.2f"%prof(coins@R.T+o).max())
# air : lampe visible
fA=CAM["A"][0]
print("bouts du phare dans la photo aerienne (mesure 2255.3 et 2281.7)")
for x,a in ((237.6,-136.75),(238.2,-137.0),(238.6,-137.2),(239,-137.4)):
    R=Rphare(rad(7),rad(-2.5),rad(6.2)); o=np.array([x,3.87,a]); print(x,a,"bouts",np.round(fA(np.array([[-L,0,0],[L,0,0]])@R.T+o),1).tolist(),"marge %.2f"%prof(coins@R.T+o).max())
