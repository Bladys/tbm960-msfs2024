# camera de la photo 08 (N279SF, porte entiere) calee SANS la fenetre : reperes de la porte + tour de porte ; puis fenetre projetee dessus et rendu dans le meme angle
import os, sys; sys.argv=["x","coind"]; src=open("refonte/retours_copie8/porte/apercu_n.py",encoding="utf8").read().split('if v=="photo"')[0].replace("P,N,T=P[g],N[g],T[g]","Ob0,P0,T0=Ob.copy(),P.copy(),T.copy(); P,N,T=P[g],N[g],T[g]"); exec(src)
sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage","refonte/retours_copie8/prise"]; import peau as K, pieces6_prise as PR; from scipy.optimize import least_squares; from scipy.spatial import cKDTree; from PIL import ImageDraw
def pr(w,X): c=(X-w[3:6])@rot(w[:3]).T; return np.stack([w[6]*c[:,0]/c[:,2]+w[7],w[6]*c[:,1]/c[:,2]+w[8]],1)
def pt(n): return P0[Ob0==list(no).index(n)].reshape(-1,3)
from scipy.cluster.vq import kmeans2
V=pt("PP_VOYANTS_BAGUES"); b=None
for sd in range(20):
    C,la=kmeans2(V,4,minit="++",seed=sd); e=((V-C[la])**2).sum()
    if len(set(la))==4 and (b is None or e<b[0]): b=(e,C)
C=b[1]; hav=C[(C[:,1]>20)&(C[:,2]>C[C[:,1]>20][:,2].mean())][0]; har=C[(C[:,1]>20)&(C[:,2]<C[C[:,1]>20][:,2].mean())][0]; bas=C[C[:,1]<8][0]; mil=C[(C[:,1]>8)&(C[:,1]<20)][0]
mi=lambda n:(pt(n).min(0)+pt(n).max(0))/2
P3=np.array([har,hav,mil,bas,mi("PP_BOUCHE_AIR"),mi("PP_BOUTON")]); P2=np.array([(183,79),(386,73),(429,224),(285.5,467),(451.3,382.4),(391.5,397.6)],float); print(P3.round(1).tolist())
c=K.C("porte_pilote"); L=c.longueur_mm if not callable(c.longueur_mm) else c.longueur_mm(); PO=K.point(c.a(np.linspace(0,L,1500)[:-1])); PO=PO[PO[:,2]>-128]
BD=np.array([(384,40),(395,80),(406,120),(420,160),(441,200),(457,250),(468,300),(479,345)],float); bn=np.array([(.96,-.27)]*4+[(.93,-.36),(.98,-.2),(.98,-.2),(.98,-.2)])
def res(w):
    e=pr(w,P3)-P2; q=pr(w,PO); d,i=cKDTree(q).query(BD); return np.r_[e.ravel(),((q[i]-BD)*bn).sum(1)*.35,(w[6]-1250)/300,(w[7]-575)/60,(w[8]-323)/60]
def vise(o,t): a=(t-o)/np.linalg.norm(t-o); r=np.cross(a,(0,1.,0)); r/=np.linalg.norm(r); R=np.stack([-r,np.cross(a,-r) if np.cross(a,-r)[1]<0 else np.cross(a,r),a]); return R
from scipy.spatial.transform import Rotation as Ro
S=[]; w14=np.load(D+"cale3_0.npy")
for o in ((-10,18,-185),(-20,15,-170),(-30,15,-160),(0,18,-190),(-10,8,-180),(-40,10,-150)):
    for fo in (900,1500):
        for m in (1,-1):
            a=np.array((22,14,-130.))-o; a/=np.linalg.norm(a); r=np.cross(a,(0,1.,0)); r/=np.linalg.norm(r); r=r*m; dn=np.cross(a,r); R=np.stack([r,dn,a])
            if R[1,1]>0 or np.linalg.det(R)<0: continue
            z=least_squares(res,np.r_[Ro.from_matrix(R).as_rotvec(),o,fo,575,323],loss="soft_l1",f_scale=3,x_scale=np.r_[[.02]*3,[1]*3,60,30,30],max_nfev=300); S.append((z.cost,z.x))
S.sort(key=lambda z:z[0]); w=S[0][1]
for k_,x in S[:3]: print("cout %.1f oeil %s f %.0f c %.0f %.0f"%(k_,x[3:6].round(1),*x[6:]))
r=res(w); print("reperes px",r[:12].reshape(-1,2).round(1).tolist(),"| bord",(r[12:20]/.35).round(1)); np.save(D+"cale08_0.npy",w)
ZP=[(217,43),(240,43.5),(260,44.5),(275,46),(283,48),(288,51),(292,55),(297,61),(310,90),(330,130),(350,170),(370,205),(385,230),(402.5,252.5),(409,262),(410,272),(407.5,290),(401,306),(393,314)]; GP=[(217,43),(211,50),(205,62),(200,80),(195,102),(191,140),(189,195),(188,250),(189,290)]
Bx=(160,20,480,345); E=4.0; im=rend(rot(w[:3]),w[3:6],w[6],w[7],w[8],Bx,E); ph=Image.open("refonte/porte6/refs/08_n279sf_porte_entiere_baie.png").convert("RGB").crop(Bx).resize(im.size,Image.LANCZOS)
c_=K.verre("vitre_porte"); L_=c_.longueur_mm if not callable(c_.longueur_mm) else c_.longueur_mm(); G=pr(w,K.exterieur(c_.a(np.linspace(0,L_,1600)[:-1]),12.0))
for a_ in (ph,im):
    d=ImageDraw.Draw(a_)
    for Z_ in (ZP,GP): d.line([((x-Bx[0])*E,(y-Bx[1])*E) for x,y in Z_],fill=(255,40,40),width=3)
    for x,y in (G-Bx[:2])*E: d.ellipse((x-1.2,y-1.2,x+1.2,y+1.2),fill=(0,230,60))
R=Image.new("RGB",(ph.width*2+6,ph.height)); R.paste(ph,(0,0)); R.paste(im,(ph.width+6,0)); R.save(D+"fen_n279.jpg",quality=92); print(R.size)
