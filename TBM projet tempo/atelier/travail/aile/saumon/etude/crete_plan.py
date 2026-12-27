import sys; sys.path[:0]=[sys.argv[1]]; sys.dont_write_bytecode=True
exec(open(sys.argv[2]+"/partie1_surface.py",encoding="utf-8").read())
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
D=np.load(sys.argv[3]); c,t=D["c"],D["t"]; q=np.arange(229,267.2,.03); v=np.linspace(-1,1,901); v=np.sign(v)*np.abs(v)**1.6; Q,V=np.meshgrid(q,v,indexing="ij"); X=brut(Q,V); T=cKDTree(X.reshape(-1,3)); d,i=T.query(c); Nn=normale_brute(Q.reshape(-1)[i],V.reshape(-1)[i]); d=np.abs(((c-X.reshape(-1,3)[i])*Nn).sum(1)); su,sl=S._long(Q.reshape(-1)[i]); tt=V.reshape(-1)[i]
g=np.linspace(-1,1,1601)      # tau -> v par la table commune
qq=Q.reshape(-1)[i]; vv=np.array([np.interp(a,S._TAU,S._S[min(int(np.searchsorted(S._QG,b)),len(S._QG)-1)]) for a,b in zip(tt,qq)])
q0,q1,v0,v1=[float(x) for x in sys.argv[5:9]]; k=float(sys.argv[9]); im=Image.new("RGB",(int((q1-q0)*k),int((v1-v0)*k)),"white"); g=ImageDraw.Draw(im); f=lambda n:((qq[n]-q0)*k,(vv[n]-v0)*k)
for a in t: 
    if d[a].max()<.045: g.polygon([f(n) for n in a],outline=(30,60,160))
for x in range(int(q0),int(q1)+1,2): g.text(((x-q0)*k,1),str(x),fill=(200,0,0)); g.line([((x-q0)*k,0),((x-q0)*k,6)],fill=(200,0,0))
for y in range(int(v0),int(v1)+1,2): g.text((1,(y-v0)*k),str(y),fill=(200,0,0))
im.save(sys.argv[4]); print(im.size)
