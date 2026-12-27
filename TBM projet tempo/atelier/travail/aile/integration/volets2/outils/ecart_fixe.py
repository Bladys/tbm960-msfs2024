"""bord bas des carenages contre F-HAHF, avec la camera FIGEE de la premiere passe (camHAHF.npy) : ecart_fixe.py <npz> [image]"""
import sys; sys.dont_write_bytecode=True
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/"; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import numpy as np, cotes_aile as G
from PIL import Image, ImageDraw
c=np.load(D+"camHAHF.npy"); p,O=c[:7],c[7:]; Z=np.load(sys.argv[1]); src=open(D+"camera3.py",encoding="utf-8").read(); g=dict(np=np,G=G,O=O,Z=Z)
for deb in ("def H(","def proj(","MOB = ","FIX = "):
    i=src.index("\n"+deb)+1; j=i
    while True:
        j=src.index("\n",j)+1
        if j>=len(src) or not src[j] in " \t": break
    exec(src[i:j],g)
H,proj,MOB,FIX=(g[n] for n in ("H","proj","MOB","FIX")); tout=[]; f=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg").convert("RGB").crop((1840,1220,2270,1400)); K=5; im=f.resize((f.width*K,f.height*K),Image.BICUBIC); d=ImageDraw.Draw(im)
for k in "ECI":
    for nom,M,col in (("mobile",MOB,(255,60,60)),("fixe",FIX,(0,220,255))):
        n="CARENAGE_%s_%s"%(nom.upper(),k); W=proj(p,H(k,Z[n])); T=Z[n+"__t"]; e=[]
        def bas(u):
            b=-1e9
            for t in T:
                q=W[t]
                for a,c_ in ((0,1),(1,2),(2,0)):
                    x0,x1=q[a][0],q[c_][0]
                    if (x0-u)*(x1-u)<=0 and x0!=x1: b=max(b,q[a][1]+(q[c_][1]-q[a][1])*(u-x0)/(x1-x0))
            return b
        for u,v in M[k]:
            b=bas(u)
            if b>-1e8: e.append((v-b)/p[3])
        s=np.array(e); r=s[:-3] if nom=="mobile" else s; tout+=list(r); print(k,nom,"modele - photo (mm, + = modele plus haut) :"," ".join("%+.1f"%x for x in s),"| moyen %.1f, max %.1f"%(np.abs(r).mean(),np.abs(r).max()))
        us=np.linspace(W[:,0].min()+.3,W[:,0].max()-.3,60); d.line([((u-1840)*K,(bas(u)-1220)*K) for u in us],fill=col,width=2)
        for u,v in M[k]: d.ellipse([(u-1840)*K-4,(v-1220)*K-4,(u-1840)*K+4,(v-1220)*K+4],outline=(255,255,0),width=2)
t=np.array(tout); print("tout : %d points, ecart absolu moyen %.1f mm, 90 %% sous %.1f mm, max %.1f mm (1 px = %.1f mm)"%(len(t),np.abs(t).mean(),np.quantile(np.abs(t),.9),np.abs(t).max(),1/p[3]))
if len(sys.argv)>2: im.save(sys.argv[2])
