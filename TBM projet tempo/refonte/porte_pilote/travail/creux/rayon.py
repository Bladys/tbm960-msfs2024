# rayon.py <prefixe> "<nom;oeil;cible;champ>|..." [champ : f_haut|f_bas] [largeur] : surface EXACTE, sans maillage ni Blender : a gauche lumiere rasante, a droite zebre
import sys; PF,VU=sys.argv[1:3]; FN=sys.argv[3] if len(sys.argv)>3 else "f_haut"; W=int(sys.argv[4]) if len(sys.argv)>4 else 640
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
from PIL import Image; from concurrent.futures import ThreadPoolExecutor; _n,_n2=P._n,P._n2; f=getattr(P,FN)
if FN=="f_haut":
    try: trous_()
    except Exception as e: print("trous",repr(e)[:200])
def par(g,Q): 
    if len(Q)<4000: return g(Q)
    with ThreadPoolExecutor(6) as ex: return np.concatenate(list(ex.map(g,np.array_split(Q,1+len(Q)//20000))))
for v in VU.split("|"):
    nom,o,c,ch=v.split(";"); o,c=(np.array([float(x) for x in z.split(",")]) for z in (o,c)); H=int(W*.75); a=_n(c-o); r=_n(np.cross(a,[0,1,0])); 
    # main droite en H : x a droite du nez ? on suit la convention des images existantes (x,-a) 
    BB=lambda p:np.array([p[0],-p[2],p[1]]); A=_n(BB(c)-BB(o)); Rr=_n(np.cross(A,[0,0,1.])); Uu=np.cross(Rr,A); inv=lambda q:np.stack([q[:,0],q[:,2],-q[:,1]],1); k=math.tan(math.radians(float(ch))/2)*2/W
    X_,Y_=np.meshgrid((np.arange(W)+.5-W/2)*k,(H/2-np.arange(H)-.5)*k); Dd=_n2(inv(A+X_.reshape(-1,1)*Rr+Y_.reshape(-1,1)*Uu)); L=np.linalg.norm(c-o); t=np.full(len(Dd),max(.2,L*.35)); viv=np.ones(len(Dd),bool); hit=np.zeros(len(Dd),bool)
    lo,hi=np.array([15.2,-11.5,-146.6]),np.array([25.9,28.8,-113.0]); 
    with np.errstate(divide="ignore",invalid="ignore"): t0=(lo-o)/Dd; t1=(hi-o)/Dd
    tn=np.nanmax(np.minimum(t0,t1),1); tx=np.nanmin(np.maximum(t0,t1),1); viv&=(tx>tn)&(tx>0); t=np.maximum(tn,.1)
    for _ in range(160):
        i=np.nonzero(viv)[0]
        if not len(i): break
        g=par(f,o+t[i,None]*Dd[i]); h=g<.003; hit[i[h]]=1; viv[i[h]]=0; j=i[~h]; t[j]+=np.clip(g[~h]*.55,.005,.4); viv[j[t[j]>tx[j]]]=0
    Pp=o+t[:,None]*Dd; i=np.nonzero(hit)[0]; N=np.zeros_like(Pp); N[i]=_n2(C.gradient(f,Pp[i],.012)); N*=np.where((N*Dd).sum(1)>0,-1,1)[:,None]
    im=np.full((len(Dd),3),235.0); la=_n(inv((Rr*.95+Uu*.25-A*.18)[None])[0]); sh=45+200*np.clip(N@la,0,1)+35*np.clip(-(N*Dd).sum(1),0,1); im[i]=sh[i,None]
    R2=Dd-2*(Dd*N).sum(1)[:,None]*N; z=np.sin(R2[:,1]*34)>0; im2=np.full((len(Dd),3),235.0); im2[i]=np.where(z[i],30,225)[:,None]
    Image.fromarray(np.hstack([im.reshape(H,W,3),im2.reshape(H,W,3)]).clip(0,255).astype(np.uint8)).save(PF+"_"+nom+".png"); print("image",PF+"_"+nom+".png",len(i),"points",np.round(Pp[len(Pp)//2+W//2],2),flush=True)
