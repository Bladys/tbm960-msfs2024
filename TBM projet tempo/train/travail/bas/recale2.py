# recalage local rapide des cadrages aopa/NN sur les vues calees : petite recherche autour d'une estimation, a la main
import json, numpy as np
from PIL import Image
TR="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train"
V=json.load(open(TR+"/vues.json"))
def ncc(im,t):
    h,w=t.shape; H,W=im.shape; s=(H+h,W+w); F=np.fft.rfft2; t0=(t-t.mean())/t.std(); A=np.fft.irfft2(F(im,s)*np.conj(F(t0,s)),s); o=np.ones_like(t); fo=np.conj(F(o,s)); mu=np.fft.irfft2(F(im,s)*fo,s)/(h*w); m2=np.fft.irfft2(F(im**2,s)*fo,s)/(h*w)
    r=(A/(h*w)/np.sqrt(np.maximum(m2-mu**2,1)))[:H-h,:W-w]; k=np.unravel_index(r.argmax(),r.shape); return r[k],k
def cherche(nom,ref,boite,s0,ds=.05,S=.5):
    """nom : cadrage a caler ; ref : vue calee ; boite : zone du cadrage qui est dans ref ; s0 : pixels photo par pixel du cadrage"""
    q=V[ref]; a=Image.open(TR+"/"+q["fichier"]).convert("L"); k0=q["w"]/1172*S; im=np.asarray(a.resize((int(a.width*k0),int(a.height*k0)),Image.LANCZOS),float); c=Image.open(TR+"/aopa/%s.jpg"%nom).convert("L").crop(boite); best=(-1,)
    for n,d in ((21,ds),(21,ds/10)):
        m=s0 if best[0]<0 else best[1]
        for sc in np.linspace(m-d,m+d,n):
            t=np.asarray(c.resize((max(4,round(c.width*sc*S)),max(4,round(c.height*sc*S))),Image.LANCZOS),float)
            if t.shape[0]>=im.shape[0] or t.shape[1]>=im.shape[1]: continue
            r,k=ncc(im,t)
            if r>best[0]: best=(r,sc,k)
    r,sc,k=best; x0=q["x0"]+k[1]/S-boite[0]*sc; y0=q["y0"]+k[0]/S-boite[1]*sc; print("%-12s sur %s : corr %.3f echelle %.4f x0 %.1f y0 %.1f w %.1f"%(nom,ref,r,sc,x0,y0,1172*sc)); return dict(photo="aopa",x0=x0,y0=y0,w=1172*sc,fichier="aopa/%s.jpg"%nom)
out={}
out["a08"]=cherche("08_b0uk3r","q49cpv",(270,120,1000,880),1.0)
out["a07"]=cherche("07_qvp61u","7b222a",(240,120,960,740),1.0)
out["a14"]=cherche("14_ldu591","q49cpv",(385,60,1000,460),1.57,.12)
json.dump(out,open(TR+"/travail/bas/vues_plus.json","w"),indent=1)
