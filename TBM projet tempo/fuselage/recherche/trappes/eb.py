import numpy as np
from scipy.optimize import least_squares
# side-on photo EB237554 : camera model, aircraft axis X aft, Y left (towards camera), image x only
cx=1920.
obs={"tip":254.,"joint":1042.8,"W1":1750.2,"W2":1943.1,"DW":2185.6,"finTE":3491.5,"nose":816.}
Y={"tip":0.,"joint":0.65,"W1":0.62,"W2":0.62,"DW":0.605,"finTE":0.,"nose":0.05}
def proj(q,X,Yv):
    X0,Z0,psi,f=q   # camera abscissa, distance from the plane of symmetry measured along the normal, yaw, focal
    dx=X-X0; dn=Z0-Yv
    xc=dx*np.cos(psi)-0*dn; 
    # camera axes: axis direction = normal rotated by psi ; depth = dn*cos + dx*sin ; lateral = dx*cos - dn*sin
    return cx+f*(dx*np.cos(psi)-dn*np.sin(psi))/(dn*np.cos(psi)+dx*np.sin(psi))
def run(L,dJW,free_f=True,f0=5775,verbose=True):
    # window arms fixed, joint = W1-dJW unknown?, tip free, finTE = tip+L
    W1=5.140
    def res(v):
        X0,Z0,psi,f,Xt,J=v
        q=(X0,Z0,psi,f)
        r=[proj(q,Xt,Y["tip"])-obs["tip"],proj(q,J,Y["joint"])-obs["joint"],proj(q,W1,Y["W1"])-obs["W1"],proj(q,W1+0.614,Y["W2"])-obs["W2"],proj(q,W1+1.3975,Y["DW"])-obs["DW"]]
        if L: r.append(proj(q,Xt+L,0)-obs["finTE"])
        r.append((f-f0)/150.)
        if dJW: r.append((W1-J-dJW)*300/1.0)
        return r
    s=least_squares(res,[1.0,16.,0.29,f0,0.6,3.0],x_scale=[1,1,0.1,1000,1,1])
    return s
for L in (10.736,10.62,10.45):
  for f0 in (5000,5775,6500):
    s=run(L,None,f0=f0); X0,Z0,psi,f,Xt,J=s.x
    # nose wheel arm
    g=lambda X:proj((X0,Z0,psi,f),X,0.05)-obs["nose"]
    a,b=0.5,4.0
    for _ in range(60):
        m=(a+b)/2
        if g(m)>0: b=m
        else: a=m
    print("L=%.3f f=%.0f psi=%.1f Z0=%.1f  tip arm %.3f joint %.3f  tip-joint %.3f joint-W1 %.3f nose wheel %.3f rms %.2f"%(L,f,np.degrees(psi),Z0,Xt,J,J-Xt,5.14-J,m,np.sqrt(np.mean(s.fun[:6]**2))))
