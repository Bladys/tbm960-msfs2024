# image 05 du N1253C (cote copilote, vue vers l'avant) : camera calee sur le bord de la glace droite et la fente, puis vrai | notre
import os, sys; sys.argv=["x","coind"]; src=open("refonte/retours_copie8/porte/apercu_n.py",encoding="utf8").read().split('if v=="photo"')[0].replace('v not in ("dr","coind","prises")','False').replace('(n.endswith("_D") and False)','(n in ("PP6_PARE_BRISE_D",) and False)'); exec(src)
sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; import peau as K; from scipy.optimize import least_squares; from scipy.spatial import cKDTree; from scipy.spatial.transform import Rotation as Ro
def pr(w,X): c=(X-w[3:6])@rot(w[:3]).T; return np.stack([w[6]*c[:,0]/c[:,2]+w[7],w[6]*c[:,1]/c[:,2]+w[8]],1)
z=1/.9421; VB=np.array([(352,95),(343,150),(330,205),(312,265),(290,325),(270,375),(252,420),(247,450),(248,478),(266,500),(268,560),(264,620),(260,670)],float)*z+(780,0)
c_=K.verre("vitre_droite"); L=c_.longueur_mm if not callable(c_.longueur_mm) else c_.longueur_mm(); l=np.arange(0,L,2.); G=K.exterieur(c_.a(l),12.); g=(G[:,2]>-137)&(G[:,1]>10.6); G=G[g]
sys.path.insert(0,"refonte/retours_copie8/prise"); import pieces6_prise as PR; Cx=PR.Creux(-1); kk=Cx.k
def h3(t,d,h): X,m,_,_=Cx.nu(np.array([float(t)]),np.array([d*kk])); return X[0]+m[0]*h*kk/25.4
FE=np.array([h3(143,4,0),h3(122,49,12),[-24.14,12.56,-117.55]]); f1=np.array([(98,362),(335,408),(295,880)],float)/1.6+(840,0)
def nrm(Q): t=np.gradient(Q,axis=0); n=np.stack([t[:,1],-t[:,0]],1); return n/np.linalg.norm(n,axis=1,keepdims=True)
nV=nrm(VB)
def res(w):
    q=pr(w,G); d,i=cKDTree(q).query(VB); e=(pr(w,FE)-f1).ravel(); return np.r_[((q[i]-VB)*nV).sum(1)*.6,np.clip(d-8,0,200)*.5,e,(np.log(max(w[6],50)/950))/.04,(w[7]-640)/6,(w[8]-360)/6,(w[3]-0)/10,(w[4]-22.5)/3,(w[5]+146)/9]
S=[]
for o in ((4,23,-150),(-4,23,-145),(10,23,-146),(0,24,-156)):
    for fo in (900,1500,2200):
        a=np.array((-10,14,-115.))-o; a/=np.linalg.norm(a); r=np.cross(a,(0,1.,0)); r/=np.linalg.norm(r)
        for m in (1,-1):
            R=np.stack([r*m,np.cross(a,r*m),a])
            if R[1,1]>0 or np.linalg.det(R)<0: continue
            q=least_squares(res,np.r_[Ro.from_matrix(R).as_rotvec(),o,fo,640,360],loss="soft_l1",f_scale=4,x_scale=np.r_[[.02]*3,[1]*3,60,20,20],max_nfev=200); S.append((q.cost,q.x))
S.sort(key=lambda q:q[0])
for k_,x in S[:3]: print("cout %.1f oeil %s f %.0f c %.0f %.0f"%(k_,x[3:6].round(1),*x[6:]))
w=S[0][1]; print("bord px",(res(w)[:13]/.6).round(1),"reperes",(pr(w,FE)-f1).round(1).tolist()); np.save(D+"cale05_0.npy",w)
Bx=(840,0,1280,720); I=Image.open("refonte/porte6/refs/video_n1253c/05_montant_droit_fente.jpg").convert("RGB"); a=rend(rot(w[:3]),w[3:6],w[6],w[7],w[8],Bx,1.6,tuple(map(float,os.environ.get('SO','.6,.65,-.45').split(',')))); R=Image.new("RGB",(a.width*2+6,a.height)); R.paste(I.crop(Bx).resize(a.size,Image.LANCZOS),(0,0)); R.paste(a,(a.width+6,0)); R.save(D+os.environ.get("NOM","c05")+".jpg",quality=92); print(R.size)
