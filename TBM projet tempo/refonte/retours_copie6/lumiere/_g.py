import numpy as np; from PIL import Image; from scipy import ndimage as N
L="refonte/retours_copie6/lumiere/"; T=[]
for f,k in ((L+"fus/parois_ao.png",1),(L+"fus/ao_2048/portes_int_ao.png",1)):
    a=np.asarray(Image.open(f).convert("RGB"))[...,0].astype(np.float32); g=N.gaussian_filter(a,4); gr=N.gaussian_gradient_magnitude(a,4); m=(g>60)&(g<230)&(gr<1); s=np.maximum(N.uniform_filter(((a-N.uniform_filter(a,3))**2)*9/8,33),0)**.5
    b=m&(s>10); h=N.uniform_filter(b.astype(np.float32),256); 
    for _ in range(3):
        y,x=np.unravel_index(h.argmax(),h.shape); y=min(max(y,175),a.shape[0]-175); x=min(max(x,175),a.shape[1]-175); T.append(Image.fromarray(a[y-175:y+175,x-175:x+175].astype(np.uint8)).resize((700,700),0)); h[max(0,y-300):y+300,max(0,x-300):x+300]=0; print(f[-20:],y,x)
o=Image.new("L",(2100,1400)); [o.paste(t,(700*(i%3),700*(i//3))) for i,t in enumerate(T)]; o.save(L+"_vu.png")
