# projection et mesure avec les cameras calees des photos : cam.py
import sys, json, math
import numpy as np
sys.dont_write_bytecode=True
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
sys.path.insert(0,W+"/nez3/train_jambe/src")
import cotes_train as K
CAM=json.load(open(W+"/nez3/train_jambe/cameras.json")); VUE=json.load(open(W+"/nez3/train_jambe/vues.json"))
class Vue:
    def __init__(s,v):
        s.q=VUE[v]; c=CAM[s.q["photo"]]; s.f=c["f"]; s.c=np.array(c["c"]); s.R=np.array(c["R"]); s.t=np.array(c["t"]); s.E=K.etat(1.0,c.get("compression",0.),c.get("braquage",0.),0.); s.k=s.q["w"]/1172
        s.pos=-(s.R.T@s.t)
    def px(s,P,os_="JAMBE",T=True):
        """points du repere T (ou H) -> pixels de la vue 1172 x 938"""
        P=np.atleast_2d(np.array(P,float)); H=(K.T2H@np.c_[P,np.ones(len(P))].T).T if T else np.c_[P,np.ones(len(P))]; H=(s.E[os_]@H.T).T[:,:3]; X=H@s.R.T+s.t; u=X[:,:2]/X[:,2:]*s.f+s.c
        return (u-[s.q["x0"],s.q["y0"]])/s.k
    def rayon(s,u,os_="JAMBE"):
        """pixel de la vue -> origine et direction dans le repere T de la jambe, pour une piece du groupe os_"""
        g=np.array(u,float)*s.k+[s.q["x0"],s.q["y0"]]; d=np.array([*((g-s.c)/s.f),1.0])@s.R; M=np.linalg.inv(s.E[os_]@K.T2H); o=(M@np.r_[s.pos,1])[:3]; d=M[:3,:3]@d; return o,d/np.linalg.norm(d)
    def sur_y(s,u,y,os_="JAMBE"):
        o,d=s.rayon(u,os_); return o+d*(y-o[1])/d[1]
    def sur_z(s,u,z,os_="JAMBE"):
        o,d=s.rayon(u,os_); return o+d*(z-o[2])/d[2]
    def sur_x(s,u,x,os_="JAMBE"):
        o,d=s.rayon(u,os_); return o+d*(x-o[0])/d[0]
