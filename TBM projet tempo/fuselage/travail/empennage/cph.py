# cph.py : projection et rayons des vues calees de photos_fus.json, en px des images de vues_fus (1200 de large)
import sys, json, numpy as np; sys.path.insert(0,"../../src"); sys.dont_write_bytecode=True
J=json.load(open("../../src/photos_fus.json",encoding="utf-8"))
class Vue:
    def __init__(s,v): q=J["vues"][v]; c=J["cameras"][q["photo"]]; s.R=np.array(c["R"]); s.pos=np.array(c["pos"]); s.f=c["f"]; s.c=np.array([c["w"]/2,c["h"]/2]); s.o=np.array([q["x0"],q["y0"]]); s.k=q["w"]/1200
    def px(s,P): X=(np.atleast_2d(np.asarray(P,float))-s.pos)@s.R.T; return (s.c+s.f*X[:,:2]/X[:,2:]-s.o)/s.k
    def rayon(s,uv): uv=np.atleast_2d(np.asarray(uv,float))*s.k+s.o; d=np.c_[(uv-s.c)/s.f,np.ones(len(uv))]@s.R; return s.pos,d/np.linalg.norm(d,axis=1)[:,None]
    def x(s,uv,x): o,d=s.rayon(uv); t=(x-o[0])/d[:,0]; return o+d*t[:,None]
