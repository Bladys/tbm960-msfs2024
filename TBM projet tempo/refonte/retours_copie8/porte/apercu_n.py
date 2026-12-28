# apercu_mod.py <vue> : module de la porte (sort_module.py), camera de la photo a cote de la photo, ou camera libre (pouces H)
import os, sys, numpy as np, time; from PIL import Image; t0=time.time(); D="refonte/retours_copie8/porte/"; v=sys.argv[1]
d=np.load(D+os.environ.get("SRC","neuf")+".npz"); P,N,T,Ob=d["P"].astype(float),d["N"].astype(float),d["T"],d["O"]; no=d["noms"].astype(str); mt=d["mats"].astype(str)
COL=dict(alu_poli_ext=(.72,.73,.74),acier_sombre=(.3,.3,.31),boitier_beige=(.6,.55,.46),bande=(.08,.08,.08),z_cuir_paroi=(.62,.55,.47),z_sable=(.78,.73,.64),z_moule_paroi=(.66,.60,.52),couture=(.86,.82,.72),noir_mat=(.02,.02,.02),chrome=(.75,.75,.76),inox=(.6,.6,.6),gris_radiateur=(.17,.17,.18),plastique_noir=(.05,.05,.05),rouge_vif=(.7,.05,.05),joint_blanc=(.8,.8,.8),fuselage_ext=(.8,.8,.82))
noir={"joint_noir","garniture_noire","caoutchouc_noir","noir_brillant","peinture_noire","noir_satin","joint_caoutchouc"}; col=np.array([COL.get(m,(.05,.05,.055) if m in noir else (.45,.45,.45)) for m in mt]); met=np.array([m in ("chrome","inox","acier_poli","alu_poli_ext","alu_brosse","alu_poli_ext") for m in mt])
cache=[i for i,n in enumerate(no) if n in ("PP6_CAPOT_MARCHEPIED","PP_BAGUE_BOUTON","PP_PLAQUE_PIED","PP_FOND_JOINT_") or (n.endswith("_D") and v not in ("dr","coind","prises")) or n in ("PP_PHARE_VERRE",)]; g=~np.isin(Ob,cache)&~np.isin(mt[T],["vitre","couture"]); P,N,T=P[g],N[g],T[g]
import os
def ajoute(f,nom):                                                                      # remplace une piece du module par un essai (V, N, F quadrilateres, T matieres)
    global P,N,T,Ob,mt,col,met
    Ob_=Ob[g] if len(Ob)!=len(P) else Ob; k=Ob_!=list(no).index(nom); e=np.load(D+f); F=e["F"]; tri=np.concatenate([F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]); q=np.r_[np.arange(len(F)),np.flatnonzero(F[:,3]>=0)]; u=np.array([list(mt).index(x) for x in e["T"]])[q]
    P,N,T,Ob=np.concatenate([P[k],e["V"][tri]]),np.concatenate([N[k],e["N"][tri]]),np.r_[T[k],u],np.r_[Ob_[k],np.full(len(tri),list(no).index(nom))]

def rot(r): t=np.linalg.norm(r)+1e-12; k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
def rend(R,o,f,cx,cy,box,E,so=(-.6,.65,-.45),SS=2):
    E=E*SS; W,H=int((box[2]-box[0])*E),int((box[3]-box[1])*E); Z=np.full((H,W),1e9); C=np.zeros((H,W,3))+.33; so=np.array(so)/np.linalg.norm(so); c=(P-o)@R.T; w=c[...,2]; ok=(w>.5).all(1); G=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ok&=((P[:,0]-o)*G).sum(1)<0; ww=np.maximum(w,.1); u=np.stack([(f*c[...,0]/ww+cx-box[0])*E,(f*c[...,1]/ww+cy-box[1])*E],2); ok&=(u.max(1)>0).all(1)&(u[...,0].min(1)<W)&(u[...,1].min(1)<H); ar=(u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,1,1]-u[:,0,1])*(u[:,2,0]-u[:,0,0]); ok&=np.abs(ar)>1e-3
    for i in np.flatnonzero(ok)[np.argsort(w[ok].min(1))]:
        a=u[i]; x0,y0=max(int(a[:,0].min()),0),max(int(a[:,1].min()),0); x1,y1=min(int(np.ceil(a[:,0].max()))+1,W),min(int(np.ceil(a[:,1].max()))+1,H)
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); l1=((X-a[0,0])*(a[2,1]-a[0,1])-(Y-a[0,1])*(a[2,0]-a[0,0]))/ar[i]; l2=((a[1,0]-a[0,0])*(Y-a[0,1])-(a[1,1]-a[0,1])*(X-a[0,0]))/ar[i]; l0=1-l1-l2; z=l0*w[i,0]+l1*w[i,1]+l2*w[i,2]; k=(l0>=-1e-6)&(l1>=-1e-6)&(l2>=-1e-6)&(z<Z[y0:y1,x0:x1])
        if not k.any(): continue
        n=l0[k][:,None]*N[i,0]+l1[k][:,None]*N[i,1]+l2[k][:,None]*N[i,2]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; p=P[i].mean(0); e=o-p; e/=np.linalg.norm(e); h=so+e; h/=np.linalg.norm(h); s=.42+.58*np.clip(n@so,0,1)+.1*n[:,1]; sp=np.clip(n@h,0,1)**(60 if met[T[i]] else 25)*(.7 if met[T[i]] else .05); Z[y0:y1,x0:x1][k]=z[k]; C[y0:y1,x0:x1][k]=col[T[i]]*s[:,None]+sp[:,None]
    return Image.fromarray((np.clip(C,0,1)**.8*255).astype(np.uint8)).resize((W//SS,H//SS),Image.LANCZOS)
def libre(o,t,f,W=1000,H=750,so=(-.6,.65,-.45)): o,t=np.array(o,float),np.array(t,float); a=(t-o)/np.linalg.norm(t-o); r=np.cross(a,(0,1.,0)); r/=np.linalg.norm(r); r=-r if False else r; dn=np.cross(a,r); r2=r; R=np.stack([r2,dn,a]); R=R if np.linalg.det(R)>0 else np.stack([-r2,dn,a]); return rend(R,o,f*W,W/2,H/2,(0,0,W,H),1.0,so)
def photo(w,ph,B,E): a=rend(rot(w[:3]),w[3:6],w[6],w[7],w[8],B,E); return [ph.crop(B).resize(a.size,Image.LANCZOS),a]
w1=np.load(D+"cale3_0.npy"); w2=np.load(D+"cale964_0.npy"); P1=Image.open("refonte/retours_copie8/photos/p14.jpg").convert("RGB"); P2=Image.open("refonte/porte6/refs/04_n964bl_face_interieure_entiere.jpg").convert("RGB")
if v=="photo": I=photo(w1,P1,(0,1000,900,2280),.9)
elif v=="ilot": I=photo(w1,P1,(480,1360,840,1720),2.6)
elif v=="n964": I=photo(w2,P2,(380,60,1330,1350),.9)
elif v=="libre": I=[libre((-3,14,-128),(22,5.0,-124),.9),libre((2,10,-122),(22,5.2,-120.5),1.5)]
elif v=="bas": I=[libre((-3,6,-134),(22,0.2,-131),1.0),libre((6,14,-128),(22.8,15,-120),1.0)]
if v=="ech": I=[libre((2,12,-126),(23,-3,-120.5),1.0,900,900),libre((8,3,-128),(23,-4,-120.5),1.0,900,900)]
if v=="oeil": I=[libre((12.6,22.3,-142.5),(24.5,10.5,-129.5),1.25,1300,900)]
if v=="coin": I=[libre((8,15,-131),(24,10.8,-119.5),2.0,1000,900),libre((10,17,-133),(24,13.5,-142.5),2.0,1000,900)]
if v=="bec": I=[libre((9,13,-129),(22.0,4.15,-124.0),9.0,1000,800),libre((14,16,-124),(22.0,4.15,-124.0),9.0,1000,800)]
if v=="trait": I=photo(w1,P1,(560,640,780,900),4.0)
if v=="coind": I=[libre((-4,16,-140),(-23,12.5,-121),2.4,1000,900,(.6,.65,-.45)),libre((4,16,-140),(23,12.5,-121),2.4,1000,900)]
if v=="n02": I=photo(np.load("refonte/retours_copie8/prise/cale02_0.npy"),Image.open("refonte/porte6/refs/video_n1253c/02_porte_vitre_prise_joint.jpg").convert("RGB"),(380,100,1100,700),1.4)
if v=="prises": I=[libre((12.6,22.3,-142.5),(21.8,20.9,-127.4),3.2,900,800),libre((14,18,-136),(22.2,20.8,-127.4),2.2,900,800),libre((-12.6,22.3,-142.5),(-21.8,20.9,-127.4),3.2,900,800,(.6,.65,-.45))]
if v=="bosse": I=[libre((12.6,22.3,-142.5),(22.0,21.9,-128.6),9.0,900,800),libre((14,18,-136),(22.0,21.9,-128.6),6.5,900,800)]
if v=="arete": I=[libre((8,18,-150),(22.4,6.0,-141.2),2.6,900,900),libre((14,20,-146),(22.4,6.0,-141.2),4.0,900,900)]
if v=="siege": I=[libre((12.6,22.3,-142.5),(21.5,20.8,-127.2),2.2,1000,800),libre((-9,24,-139),(21.5,20.8,-127.2),4.0,1000,800)]
if v=="p2": I=photo(w1,P1,(0,1150,700,1430),2.0)
if v=="p34": I=photo(w1,P1,(300,620,780,1340),1.7)
if v=="b2": I=photo(w2,P2,(330,250,1200,620),1.7)
if v=="b3": I=photo(w2,P2,(0,200,1250,760),1.2)
if v=="p3": I=photo(w1,P1,(0,700,800,1450),1.4)
if v=="tour": I=[libre((8,10,-122),(23,4.2,-123.8),2.2,900,700),libre((6,8,-140),(22,3.2,-141),1.7,900,700)]
if v=="tour2": I=[libre((9,6,-112),(22,4,-117.5),1.5,900,700),libre((10,1,-128),(22,2.5,-123),1.6,900,700)]
if v=="fh":
    wf=np.load(D+"calefh_0.npy"); PF=Image.open("refonte/porte6/refs/01_fhahf_porte_ouverte_tranche_cadre.jpg").convert("RGB").resize((1449,2576),Image.LANCZOS); PF=Image.fromarray((np.clip((np.asarray(PF)/255.),0,1)**.55*255).astype(np.uint8)); I=photo(wf,PF,(300,930,650,1740),1.35)
if v=="fhp":
    wf=np.load(D+"calefh_0.npy"); PF=Image.open("refonte/porte6/refs/01_fhahf_porte_ouverte_tranche_cadre.jpg").convert("RGB").resize((1449,2576),Image.LANCZOS); I=photo(wf,PF,(360,580,590,1080),2.0)
if v=="n9": I=photo(w2,P2,(960,380,1440,1000),2.0)
if v=="dr": I=[libre((-6,14,-146),(-22,22,-127),1.5,900,800,(.6,.65,-.45)),libre((-2,20,-128),(-22,21,-125),1.5,900,800,(.6,.65,-.45)),libre((8,20,-146),(22.5,21.5,-127),1.5,900,800)]
if v=="eclats": I=[libre((4,-5,-129),(23,1.2,-126.0),2.2,900,800),libre((10,-7,-120),(23,1.0,-125.5),2.0,900,800)]
if v=="avant": I=[libre((8,4,-108),(23,2.5,-117.0),2.0,900,800),libre((5,-4,-114),(23,1.0,-117.5),2.0,900,800)]
if v=="cran": I=[libre((9,13,-129),(22,4.6,-122.6),2.4,1000,800),libre((10,9,-121),(22,4.4,-123.2),2.6,1000,800)]
if v=="face": I=photo(w1,P1,(0,1000,900,2280),.9)[1:]
if v=="bout": I=photo(w1,P1,(40,1780,340,2080),2.6)+[libre((6,8,-140),(22,3.2,-141),1.6)]
if v=="pied": I=[libre((8,10,-122),(23,4.2,-123.8),2.2),libre((9,6,-112),(22,4,-117.5),1.5)]
h=max(i.height for i in I); o=Image.new("RGB",(sum(i.width for i in I)+6*(len(I)-1),h)); x=0
for i in I: o.paste(i,(x,0)); x+=i.width+6
o.thumbnail((2000,2000)); o.save(D+os.environ.get("NOM","nu")+"_%s.jpg"%v,quality=90); print(v,o.size,round(time.time()-t0,1))
