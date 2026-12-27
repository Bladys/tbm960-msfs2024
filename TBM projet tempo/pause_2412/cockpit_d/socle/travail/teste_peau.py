import sys, time, numpy as np
sys.path.append("H:/TBM 980/TBM 960/TBM projet tempo/avion/src/fuselage"); t=time.time(); import surface_fuselage as SF
A=np.linspace(-330,-100,18); H=np.radians(np.linspace(-180,180,25)); aa,hh=np.meshgrid(A,H,indexing="ij"); V=np.asarray(SF.point(hh.ravel(),aa.ravel(),-1.0)); print(V.shape,V.min(0),V.max(0),time.time()-t); i=7*25+4; print(V[i], SF.point(hh.ravel()[i],aa.ravel()[i],-1.0))
