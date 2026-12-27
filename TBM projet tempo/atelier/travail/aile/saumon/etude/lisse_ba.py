import sys, io, contextlib
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
import numpy as np
from scipy.interpolate import UnivariateSpline, PchipInterpolator
q=np.arange(244,267.01,.5); b=ba(q); k=np.gradient(np.gradient(b,q),q); r=dict(zip((249.5,250.5,251.5,252.5,253.5,254.5,255.5,256.5),(.28,.0,-.2,-.04,.1,.07,.05,-.02)))
print("ba et courbure:",[(round(float(x),1),round(float(y),2),round(float(z),2)) for x,y,z in zip(q,b,k)])
qq=np.array([246,247,248]+list(r)+[257.5,259,261,263,265,267.]); cib=np.array([float(ba(x))+r.get(x,0) for x in qq]); w=np.array([3,3,2]+[1.2,1.5,2,2,2,2,2,2]+[3]*6); s=UnivariateSpline(qq,cib,w=w,k=4,s=.35); print("cible-lisse",np.round(cib-s(qq),2).tolist()); kk=np.gradient(np.gradient(s(q),q),q); print("courbure lisse",np.round(kk,2).tolist())
B0=lambda x: float(_BA0(x)); print("NEZ propose",[(x,round(float(s(x))-B0(x),2)) for x in (247.5,248.25,249,249.75,250.5,251.25,252,253,254,255,256,257,258)]); print("NEZ actuel ",[(x,round(float(_av(x)),2)) for x in (247.5,248.25,249,249.75,250.5,251.25,252,253,254,255,256,257,258)])
