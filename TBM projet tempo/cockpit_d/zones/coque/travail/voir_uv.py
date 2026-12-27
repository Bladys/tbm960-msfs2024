import numpy as np, sys, json
from PIL import Image, ImageDraw
E=sys.argv[1] if len(sys.argv)>1 else "essai"
Z=np.load("uv_essai.npz" if E=="essai" else "uv.npz"); F=np.load("nappes_essai.npz" if E=="essai" else "nappes_fige.npz"); I=json.loads(bytes(F["info"]).decode())
im=Image.new("RGB",(1400,1400),(20,20,24)); d=ImageDraw.Draw(im); rng=np.random.default_rng(1)
for k,m in enumerate(I):
    if "%d_uv"%k not in Z.files or "CKP_VERRE" in m["fin"]: continue
    u=Z["%d_uv"%k]; q=F["%d_b_q"%k]; v=F["%d_b_v"%k]; _,r=np.unique(np.round(v*0.0254/2e-6).astype(np.int64),axis=0,return_inverse=True); r=r.ravel(); c=tuple(int(x) for x in rng.integers(70,255,3)); i=0
    for l in Z["%d_src"%k]:
        g=r[q[l]]; n=sum(g[j]!=g[j-1] for j in range(4)); p=u[i:i+n]; i+=n; d.polygon([(x*1400,(1-y)*1400) for x,y in p],fill=c)
im.save("images/suite.png")
