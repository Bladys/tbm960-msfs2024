# bl cab_quoi.py <scene.npz> <image> <largeur> ox oy oa cx cy ca hfov : une couleur par piece, aretes en noir ; repere H
import bpy,sys,json,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from collections import Counter; import colorsys
A=sys.argv[sys.argv.index("--")+1:]; Z=np.load(A[0]); P=Z["P"]/.0254; W=int(A[2]); n=[float(x) for x in A[3:]]; o,c,hf=np.array(n[:3]),np.array(n[3:6]),n[6]
if "M" in Z: M=Z["M"]; me=json.loads(str(Z["meta"])); nm=[m["noeud"]+"/"+m["mat"] for m in me]
g=np.linalg.norm(P.mean(1)-c,axis=1)<np.linalg.norm(c-o)*1.6; idx=np.flatnonzero(g); V=P[g].reshape(-1,3); b=BVHTree.FromPolygons(V.tolist(),np.arange(len(V)).reshape(-1,3).tolist())
d=c-o; d/=np.linalg.norm(d); r=np.cross(d,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,d); H=int(W*.75); t=np.tan(np.radians(hf)/2); I=np.full((H,W),-1)
for j in range(H):
    for i in range(W):
        v=d+r*(2*(i+.5)/W-1)*t+u*(1-2*(j+.5)/H)*t*H/W; k=b.ray_cast(Vector(o),Vector(v/np.linalg.norm(v)))[2]
        if k is not None: I[j,i]=idx[k]
Mi=np.where(I>=0,M[I],-1); cc=Counter(Mi.ravel().tolist()); im=np.ones((H,W,3))*.5
for q,(k,x) in enumerate(cc.most_common()):
    if k<0: continue
    col=colorsys.hsv_to_rgb((q*.381966)%1,.55,.95); im[Mi==k]=col; print(x,nm[k],[round(255*z) for z in col])
e=np.zeros((H,W),bool); e[:,1:]|=I[:,1:]!=I[:,:-1]; e[1:]|=I[1:]!=I[:-1]; im[e]*=.55
J=bpy.data.images.new("q",W,H); J.pixels.foreach_set(np.concatenate([im,np.ones((H,W,1))],2)[::-1].astype(np.float32).ravel()); J.filepath_raw=A[1]; J.file_format="PNG"; J.save()
