# planche photo | rendu | melange pour les images de la video : superpose_cale.py <dossier des rendus> <vue> <sortie> [x0 y0 x1 y1 en pixels 1920x1080] [E] [gamma photo] [suffixe]
import sys, json, numpy as np; sys.dont_write_bytecode=True
from PIL import Image; from scipy.ndimage import map_coordinates, sobel, gaussian_filter
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; CJ=json.load(open(SP+"/train/travail/soute/outils/cams.json"))
CH=dict(z1ljcq=(2.0,1.15)); CH.update({k:(.75,.45) for k in ("1872","1899")}); CH["1820"]=(.80,.50)
PH={"z1ljcq":("photos/z1ljcq.jpg",lambda u,v:(u/1.5,v/1.5)),"1872":("photos/puits_ar_1872_grand.jpg",lambda u,v:(47+1.13*(u-300),80+1.604*(v-200))),"1899":("photos/puits_ar_1899_grand.jpg",lambda u,v:(13+1.305*(u-950),93+1.851*(v-250))),"1820":("photos/porte_g_ext_1820.jpg",lambda u,v:(.61*u,.868*v))}
def main(dos,vue,sortie,b=None,E=1.,gam=.75,suf=""):
    c=CJ[vue]; f,k1,k2=c["I"]; xm,ym=CH[vue]; b=b or dict(z1ljcq=(420,0,1900,1080),**{"1872":(300,150,1300,750),"1899":(940,200,1850,760),"1820":(0,0,1900,1080)})[vue]; W,H=int((b[2]-b[0])*E),int((b[3]-b[1])*E); s,t=np.meshgrid(np.arange(W),np.arange(H)); u=b[0]+(s+.5)/E; v=b[1]+(t+.5)/E
    xd,yd=(u-960)/f,(v-540)/f; x,y=xd.copy(),yd.copy()
    for _ in range(80): r2=x*x+y*y; k=1+k1*r2+k2*r2*r2; x,y=xd/k,yd/k
    R=np.asarray(Image.open("%s/c_%s%s.png"%(dos,vue,suf)).convert("RGB")).astype(float); h,w=R.shape[:2]; pu,pv=(x+xm)/(2*xm)*w-.5,(y+ym)/(2*ym)*h-.5; A=np.stack([map_coordinates(R[...,i],[pv,pu],order=1,mode="constant") for i in range(3)],-1)
    P=np.asarray(Image.open(SP+"/train/"+PH[vue][0]).convert("RGB")).astype(float); qu,qv=PH[vue][1](u,v); B=np.stack([map_coordinates(P[...,i],[qv,qu],order=1,mode="constant") for i in range(3)],-1); B=255*(B/255)**gam
    g=gaussian_filter(A.mean(-1),1.0); e=np.hypot(sobel(g,0),sobel(g,1)); e=np.clip(e/60,0,1)[...,None]; C=B*(1-e)+np.array([60,255,120])*e; M=.5*A+.5*B
    n=np.concatenate([np.concatenate([B,A],1),np.concatenate([C,M],1)],0); Image.fromarray(n.clip(0,255).astype(np.uint8)).save(sortie,quality=90); print(sortie,n.shape)
if __name__=="__main__":
    a=sys.argv[1:]; b=tuple(float(x) for x in a[3:7]) if len(a)>=7 else None; main(a[0],a[1],a[2],b,float(a[7]) if len(a)>7 else (.66 if b is None else 1.),float(a[8]) if len(a)>8 else .7,a[9] if len(a)>9 else "")
