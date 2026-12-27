"""profil des nervures sur la silhouette (extremite lointaine de la cale avant ; extremite proche de la cale arriere) + erreur par tirages"""
import numpy as np, json, sys
from PIL import Image
sys.path.insert(0,sys.path[0]); from pose_e18 import coupe,proj
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from mesure_e18 import bloc,arD,avD
p=json.load(open(sys.path[0]+"/pose_e18.json")); mm=25.4
im=np.asarray(Image.open(sys.path[0]+"/../commons/TBM930_N2PD_EBACE2018_BL7C0504_5677.jpg").convert("L"),float)
with contextlib.redirect_stdout(io.StringIO()):
    g,u,n,k=bloc("av",(4537,2699.8),(4609,2704.5),{},avD); g2,u2,n2,k2=bloc("ar",(4303,2676.0),(4372,2681.3),{},arD)
# face lointaine de la cale avant : meme plan decale de L vers la gauche de l'avion ; L tel que le pied lointain (4668,2689) soit au sol
nn=n if n[0]>0 else -n; k_=nn@g
F=coupe(p,np.array([[4671,2686.5],[4660,2693]]),[0,1,0],0); print("pied lointain au sol",F.round(2),"longueur du bloc avant (mm)",((F@nn-k_)*mm).round(0))
def bord(y,x0,x1,sens):
    r=im[y,x0:x1]; r=np.convolve(np.pad(r,1,mode="edge"),[.25,.5,.25],"valid"); return r
# bord droit, de l'exterieur (clair) vers l'interieur (sombre)
pts=[]
for y in range(2595,2684):
    x=np.arange(4615,4700); r=im[y,4615:4700]; clair=np.median(im[y,4686:4700]); j=len(x)-1; seuil=clair-28 if clair<140 else clair-45
    while j>0 and r[j]>seuil: j-=1
    if j<len(x)-1: xb=x[j]+(seuil-r[j])/(r[j+1]-r[j]); pts.append((xb+.5,y+.5))
P=np.array(pts); L=300/mm
X=coupe(p,P,nn,k_+L); o=g+nn*L; U=np.c_[(X-o)@u,X[:,1]]*mm
if __name__=="__main__":
    print("cale avant, bout lointain : point (le long, hauteur) mm"); print(U[::4].round(0).tolist())
    m=(U[:,1]>35)&(U[:,1]<135); a,b=np.polyfit(U[m,1],U[m,0],1); d=np.array([a,1])/np.hypot(a,1); nr=np.array([d[1],-d[0]]); s=(U-[b,0])@d; e=(U-[b,0])@nr; print("pente de la face %.1f deg"%np.degrees(np.arctan2(1,-a)))
    o_=np.argsort(s); s=s[o_]; e=e[o_]; gs=np.arange(s.min(),s.max(),2); ge=np.interp(gs,s,e); print("abscisse le long de la pente (mm) : ecart a la droite (mm, + = saillie)"); print(" ".join("%d:%.1f"%(x,v) for x,v in zip(gs,ge)))
    mx=[gs[i] for i in range(1,len(gs)-1) if ge[i]>ge[i-1] and ge[i]>=ge[i+1]]; mn=[gs[i] for i in range(1,len(gs)-1) if ge[i]<ge[i-1] and ge[i]<=ge[i+1]]; print("cretes",np.round(mx),"creux",np.round(mn)); print("haut max %.0f mm ; le long max %.0f mm a hauteur %.0f"%(U[:,1].max(),U[:,0].max(),U[U[:,0].argmax(),1]))
    # tirages : 1 px sur chaque point du pied, pose +-, pneu
    rng=np.random.default_rng(1); from scipy.optimize import least_squares
    D=[[],[],[],[]]
    for i in range(200):
        q=np.array(p)*1.0; q[0]*=1+rng.normal(0,.01); q[4:7]+=rng.normal(0,1,3)*[3,.7,2]*.5
        import mesure_e18 as M; M.p=list(q)
        with contextlib.redirect_stdout(io.StringIO()) as f:
            M.bloc("ar",(4303+rng.normal(0,1),2676+rng.normal(0,1)),(4372+rng.normal(0,1),2681.3+rng.normal(0,1)),{"s":(4338+rng.normal(0,1),2601+rng.normal(0,1)),"g":(4297.5+rng.normal(0,1),2664),"d":(4380.7+rng.normal(0,1),2670)},arD)
        t=f.getvalue().splitlines(); D[0].append(float(t[1].split("hauteur ")[1].split()[0])); D[1].append(float(t[3].split("le long ")[1].split()[0])-float(t[2].split("le long ")[1].split()[0])); D[2].append(float(t[4].split("diametre ")[1].split()[0]))
    print("cale arriere : hauteur %.0f +- %.0f ; largeur hors tout %.0f +- %.0f ; disque %.1f +- %.1f (1 ecart-type)"%(np.mean(D[0]),np.std(D[0]),np.mean(D[1]),np.std(D[1]),np.mean(D[2]),np.std(D[2])))
