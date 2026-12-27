import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/"
c=np.load(D+"cam_n755.npz")["c"]; b=np.load(D+"bords2_34.npz")
def rot(v): t=np.linalg.norm(v); k=v/max(t,1e-12); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def proj(X): R=rot(c[3:6]); q=(X-c[:3])@R.T; f=np.exp(c[6]); return np.stack([952+c[7]+f*q[:,0]/q[:,2],510+c[8]+f*q[:,1]/q[:,2]],1)
im=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/volets_photos/avions/N755JG_TBM900_volet_LDG.jpg").convert("L"); a=np.asarray(im,float); a=gaussian_filter(a,.6)
T=[]
for k in "ECI":
    s=b["s"+k]; B,Q=proj(b["bas"+k]),proj(b["bas20"+k]); u=(Q-B)/20.; d=np.arange(-40,45,.5); P=np.array([map_coordinates(a,[B[i,1]+d*u[i,1],B[i,0]+d*u[i,0]],order=1) for i in range(len(s))]); print("==",k,"bord de fuite du modele",proj(b["bf"+k]).round(1),"px/mm",np.linalg.norm(u,axis=1).mean().round(2))
    I=(P-P.min(1,keepdims=True)); T.append(np.repeat(np.repeat(np.clip((P-60)/(220-60)*255,0,255).T,4,0),6,1))
    for i in range(0,len(s),6):
        m=P[max(0,i-3):i+4].mean(0); f=m-gaussian_filter(m,14); z=np.nonzero((d>-34)&(d<36))[0]; L=[j for j in z[2:-2] if f[j]==f[j-2:j+3].min() and f[j]<-1.0]; L=sorted(L,key=lambda j:f[j])[:3]; print("s %3d"%s[i]," ".join("%+5.1f (%.1f)"%(d[j],f[j]) for j in L))
W=max(t.shape[1] for t in T); F=np.concatenate([np.pad(t,((0,14),(0,W-t.shape[1]))) for t in T]); Image.fromarray(F.astype(np.uint8)).save(D+"ref/trait_redresse_n755.png"); print(F.shape)
