# recale les cadrages de la photo de face (aopa/NN) sur ceux qui sont deja reperes
import json, numpy as np
from PIL import Image
TR="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train"
V=json.load(open(TR+"/vues.json"))
def gris(p): return np.asarray(Image.open(p).convert("L"),float)
def pose_ref():
    # mosaique de reference a l'echelle 0,5 de la photo entiere
    S=.5; im=np.zeros((int(6200*S),int(4200*S))); m=np.zeros_like(im)
    for v in ("3l95vt","28kemb","7b222a","6prd11","q49cpv","ia07gt"):
        q=V[v]; a=Image.open(TR+"/"+q["fichier"]).convert("L"); a=a.crop((0,0,1172,886 if v=="ia07gt" else 938)); W=int(q["w"]*S); H=int(a.height*q["w"]/1172*S); a=np.asarray(a.resize((W,H),Image.LANCZOS),float); x,y=int(q["x0"]*S),int(q["y0"]*S); h=min(H,im.shape[0]-y); w=min(W,im.shape[1]-x); im[y:y+h,x:x+w]=a[:h,:w]; m[y:y+h,x:x+w]=1
    return im,m,S
im,m,S=pose_ref()
def ncc(t):
    h,w=t.shape; H,W=im.shape; F=np.fft.rfft2; s=(H+h,W+w); t0=(t-t.mean())/t.std(); A=np.fft.irfft2(F(im,s)*np.conj(F(t0,s)),s); o=np.ones_like(t); mu=np.fft.irfft2(F(im,s)*np.conj(F(o,s)),s)/(h*w); m2=np.fft.irfft2(F(im**2,s)*np.conj(F(o,s)),s)/(h*w); mm=np.fft.irfft2(F(m,s)*np.conj(F(o,s)),s)/(h*w)
    r=A/(h*w)/np.sqrt(np.maximum(m2-mu**2,1)); r[mm<.98]=-1; r=r[:H-h,:W-w]; k=np.unravel_index(r.argmax(),r.shape); return r[k],k
out={}
for n,(box) in {"07_qvp61u":(200,350,900,900),"08_b0uk3r":(260,0,1100,900),"14_ldu591":(380,150,900,900),"13_dtf9a4":None}.items():
    if box is None: continue
    a=Image.open(TR+"/aopa/%s.jpg"%n).convert("L"); best=None
    for sc in np.linspace(.6,1.7,56):            # sc : pixels photo par pixel du cadrage
        c=a.crop(box); c=c.resize((int(c.width*sc*S),int(c.height*sc*S)),Image.LANCZOS)
        if c.height>im.shape[0]-4 or c.width>im.shape[1]-4: continue
        r,k=ncc(np.asarray(c,float))
        if best is None or r>best[0]: best=(r,sc,k)
    for sc in np.linspace(best[1]-.02,best[1]+.02,21):
        c=a.crop(box); c=c.resize((int(c.width*sc*S),int(c.height*sc*S)),Image.LANCZOS); r,k=ncc(np.asarray(c,float))
        if r>best[0]: best=(r,sc,k)
    r,sc,k=best; x0=k[1]/S-box[0]*sc; y0=k[0]/S-box[1]*sc; print(n,"corr %.3f echelle %.4f x0 %.1f y0 %.1f w %.1f"%(r,sc,x0,y0,1172*sc)); out[n]=dict(photo="aopa",x0=x0,y0=y0,w=1172*sc,fichier="aopa/%s.jpg"%n)
json.dump(out,open(TR+"/travail/bas/vues_plus.json","w"),indent=1)
