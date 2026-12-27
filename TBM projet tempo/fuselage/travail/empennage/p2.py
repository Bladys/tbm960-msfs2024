# p2.py : vue de profil N2PD (n2pd_4210_3840.jpg) calee ; px(P), sur la coque : inv_c(uv, delta) -> (x,y,a) ; dans un plan x = x0 : plan(uv,x0)
import json, numpy as np
from scipy.optimize import least_squares
_c=json.load(open("cams.json"))["cameras"]["p2"]; R=np.array(_c["R"]); pos=np.array(_c["pos"]); f=_c["f"]; c0=np.array([1920,1280.])
def px(P): X=(np.atleast_2d(np.asarray(P,float))-pos)@R.T; return c0+f*X[:,:2]/X[:,2:]
def ray(uv): uv=np.atleast_2d(np.asarray(uv,float)); d=np.c_[(uv-c0)/f,np.ones(len(uv))]@R; return d/np.linalg.norm(d,axis=1)[:,None]
def plan(uv,x0): d=ray(uv); return pos+d*((x0-pos[0])/d[:,0])[:,None]
def inv_c(uv,E,delta=0.0,x0=3.0):
    x=float(x0)
    for _ in range(60): P=plan([uv],x)[0]; x=.5*x+.5*(float(E.coque(E.th_y(P[1],P[2]),P[2])[0])-delta)
    return plan([uv],x)[0]
