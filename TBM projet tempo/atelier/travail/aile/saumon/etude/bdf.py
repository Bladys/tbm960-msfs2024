import sys, io, contextlib
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
import numpy as np
q=np.arange(240,266.01,.5); su,sl=S._long(q); P=pt(q,-su); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
t=np.gradient(P,s,axis=0); ang=np.degrees(np.unwrap(np.arctan2(t[:,1],t[:,2]))); k=np.gradient(ang,s)
for i in range(0,len(q),1): print("q %.1f  x %.2f y %.2f a %.3f  angle dans le plan y-a %.1f  courbure %.1f deg/in  corde dessus %.2f dessous %.2f"%(q[i],*P[i],ang[i],k[i],su[i],sl[i]))
