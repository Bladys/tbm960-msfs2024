import numpy as np; from PIL import Image
def r(f,px,l=(-.62,-.45,.42)):
    N=np.asarray(Image.open(f)).astype(float)/127.5-1; N/=np.linalg.norm(N,axis=2,keepdims=True); l=np.array(l)/np.linalg.norm(l); k=int(45/96*2048); N=N[:k,:k]; d=np.clip(N@l,0,1); hh=l+[0,0,1]; hh/=np.linalg.norm(hh); s=np.clip(N@hh,0,1)**6*.012; v=.011*d*3+s; v=np.clip(v*4.2,0,1); return Image.fromarray((255*np.where(v<.0031,12.92*v,1.055*v**(1/2.4)-.055)).astype(np.uint8)).resize((px,px),Image.LANCZOS)
o=Image.new("L",(1400,700)); o.paste(r("reprise/grain_v1.png",700),(0,0)); o.paste(r("grain/TBM960_DETAIL_CASQUETTE_NORM.png",700),(700,0)); o.save("reprise/grains.png")
