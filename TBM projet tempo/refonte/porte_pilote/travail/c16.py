exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
from PIL import Image
trous_(); D0="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/"
z=np.load(D0+"haut.npz"); R=np.asarray(VERS_BLENDER)[:3,:3]; V=z["V"]/IN@R; N=(z["N"]@R).reshape(-1,3,3); F_=z["F"]; T=V[F_]
o=np.array((12.76,21.94,-142.34)); zz=np.array((19.6,22.4,-129.0))-o; zz/=np.linalg.norm(zz); x=np.cross(zz,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(x,zz); W=560; L_=.5
Z=np.full((W,W),1e9); NN=np.zeros((W,W,3)); PP_=np.zeros((W,W,3)); ID=np.full((W,W),-1)
D=T-o; t=D@zz; su=(D@x/t/L_+.5)*W; sv=(.5-D@y/t/L_)*W
for f in range(len(T)):
    if t[f].min()<1: continue
    a0,a1=int(max(su[f].min(),0)),int(min(su[f].max()+1,W-1)); b0,b1=int(max(sv[f].min(),0)),int(min(sv[f].max()+1,W-1))
    if a1<a0 or b1<b0: continue
    X_,Y_=np.meshgrid(np.arange(a0,a1+1)+.5,np.arange(b0,b1+1)+.5); A,B,C1=[(su[f][i],sv[f][i]) for i in range(3)]; de=(B[1]-C1[1])*(A[0]-C1[0])+(C1[0]-B[0])*(A[1]-C1[1])
    if abs(de)<1e-9: continue
    l0=((B[1]-C1[1])*(X_-C1[0])+(C1[0]-B[0])*(Y_-C1[1]))/de; l1=((C1[1]-A[1])*(X_-C1[0])+(A[0]-C1[0])*(Y_-C1[1]))/de; l2=1-l0-l1; m=(l0>=0)&(l1>=0)&(l2>=0); w=np.stack([l0/t[f][0],l1/t[f][1],l2/t[f][2]],-1); s=w.sum(-1); zz_=1/np.where(s>0,s,1e-9); w=w*zz_[...,None]; sl=(slice(b0,b1+1),slice(a0,a1+1)); m&=zz_<Z[sl]; Z[sl][m]=zz_[m]; NN[sl][m]=(w@N[f])[m]; PP_[sl][m]=(w@T[f])[m]; ID[sl][m]=f
h=ID>=0; n=NN[h]; n/=np.linalg.norm(n,axis=1)[:,None]; p=PP_[h]; g=np.stack([f_haut(p+e,1)-f_haut(p-e,1) for e in np.eye(3)*.035],1); g/=np.maximum(np.linalg.norm(g,axis=1),1e-9)[:,None]
an=np.degrees(np.arccos(np.clip((n*g).sum(1),-1,1))); I=np.zeros((W,W)); I[h]=np.clip(an*12,0,255); Lu=np.array([-.2,-.6,-.7]); Lu/=np.linalg.norm(Lu); S1=np.zeros((W,W)); S2=np.zeros((W,W)); S1[h]=127+125*(n@Lu); S2[h]=127+125*(g@Lu)
aretes=np.zeros((W,W)); aretes[:,1:]=(ID[:,1:]!=ID[:,:-1])*90; 
Image.fromarray(np.vstack([np.hstack([S1,S2]),np.hstack([I,np.maximum(aretes,S1*.6)])]).astype(np.uint8)).save(D0+"normales.png")
