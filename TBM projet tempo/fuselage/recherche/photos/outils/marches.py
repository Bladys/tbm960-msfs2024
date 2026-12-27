# Geometry of the folding stairs from single photographs, vectorised. Frame: x aft along the hinge (0 = front end of treads), y outboard, z up
import numpy as np, importlib.util, os, sys, time
from scipy.optimize import least_squares
D=os.path.dirname(os.path.abspath(__file__))
def load(n):
    s=importlib.util.spec_from_file_location(n,os.path.join(D,n+".py")); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
an=load("angles"); W=0.39
def proj(P,p,cx,cy):
    r,u,w=an.basis(*p[3:6]); d=P-p[:3]; z=d@w; z=np.where(z<1e-3,1e-3,z); return np.c_[cx+p[6]*(d@r)/z,cy-p[6]*(d@u)/z]
def solve(model,uv,npar,m0,cx,cy,starts,sig,f0=None,sf=None,lo=None,hi=None):
    def R(p):
        e=(proj(model(p[7:]),p,cx,cy)-uv)/sig; r=e.ravel()
        return np.append(r,(p[6]-f0)/sf) if f0 else r
    out=[]
    for c in starts:
        try: r=least_squares(R,[*c,*m0],loss="soft_l1",x_scale=[.3,.3,.3,.2,.2,.1,c[6]/10]+[.1]*npar,max_nfev=400,bounds=(lo,hi))
        except Exception as ex: continue
        out.append((r.cost,tuple(r.x),r))
    out.sort(key=lambda t:t[0]); c,p,r=out[0]; p=np.array(p)
    J=r.jac; dof=max(1,J.shape[0]-J.shape[1]); cov=np.linalg.pinv(J.T@J)*max(1,2*c/dof)
    return p,c,(proj(model(p[7:]),p,cx,cy)-uv),np.sqrt(np.diag(cov)),[round(o[0],2) for o in out[:6]]
def n2pd(f0=None,sf=None):
    uv=np.array([(1252.5,3920),(1849,4002.5),(1033.1,4444.2),(1629.7,4545.7),(1213.6,4347.1),(1738.1,4434.2),(749.6,5126.7),(1384.1,5271.0),(1009.9,4950),(1565.8,5070.9)],float)
    M=lambda g:np.array([(0,0,0),(W,0,0),(0,g[1],g[2]),(W,g[1],g[2]),(0,g[0],g[2]),(W,g[0],g[2]),(0,g[4],g[5]),(W,g[4],g[5]),(0,g[3],g[5]),(W,g[3],g[5])])
    st=[(x,y,z,yw,-.3,0,f0 or 4200) for x in (.4,1.0,1.6) for y in (1.3,2.2) for z in (.3,.9) for yw in (-.5,-.1)]
    return solve(M,uv,6,[.05,.25,-.25,.25,.5,-.5],1920,2880,st,4,f0,sf,[-1,.6,-.5,-1.3,-1.2,-.4,2500]+[-.5,-.2,-.6,-.4,.0,-1.0],[3,5,2.5,1.3,.4,.4,9000]+[.5,.8,-.05,.8,1.2,-.2])
def n101(f0=None,sf=None):
    uv=np.array([(580,390),(753.3,301.7),(618.3,269.3),(804,760),(915,564.3),(731.7,500.7),(601.7,619.3)],float)
    M=lambda g:np.array([(0,0,0),(W,0,0),(W,g[0],0),(0,g[2],g[3]),(W,g[2],g[3]),(W,g[1],g[3]),(0,g[1],g[3])])
    st=[(x,y,z,yw,pt,0,f0 or 700) for x in (-.5,-1.0) for y in (.3,.9) for z in (.4,.8) for yw in (.5,1.1) for pt in (-.7,-.3)]
    return solve(M,uv,4,[-.2,.0,.25,-.25],538.5,403.5,st,2,f0,sf,[-2.5,-.5,.05,-.3,-1.4,-.5,250]+[-.6,-.5,.0,-.6],[.2,2.5,2.0,1.6,.3,.5,1600]+[-.05,.5,.8,-.05])
if __name__=="__main__":
    t=time.time(); p,c,e,s,cs=n2pd(); print("#### N2PD TBM 930: cost %.2f %s camera x %.2f y %.2f z %.2f yaw %.1f pitch %.1f roll %.1f | focal %.0f px = %.1f mm (+-%.0f px) [%.0fs]"%(c,cs,*p[:3],*np.degrees(p[3:6]),p[6],p[6]*36/5760,s[6],time.time()-t))
    print("  residuals px",e.round(0).astype(int).tolist()); g=p[7:]; sg=s[7:]
    print("  middle tread: rear y %.3f, nosing y %.3f (depth %.3f), z %.3f"%(g[0],g[1],g[1]-g[0],g[2])); print("  bottom tread: rear y %.3f, nosing y %.3f (depth %.3f), z %.3f"%(g[3],g[4],g[4]-g[3],g[5])); print("  1-sigma",sg.round(3))
    cam=an.Cam(p[:7],1920,2880); np.save(os.path.join(D,"cam_n2pd_marches.npy"),p)
    for n,xy,X in (("hinge axis, front bolt end",(1232.5,3861.5),-.05),("hinge axis, aft end cap",(1997.5,3950),W+.06),("front string, outer corner of the bend",(1217.5,3902.5),-.02),("aft string, outer corner of the bend",(1870,3975),W+.02),("front string kink",(1037,4444),-.02),
                   ("middle tread pivot, front",(1191.0,4343.3),.005),("middle tread pivot, aft",(1746,4419),W-.005),("bottom tread pivot, front",(1018.7,4867.2),.0),("bottom tread pivot, aft",(1615.9,4987.6),W+.0),
                   ("aft link, upper pivot",(1662.9,4565.8),W+.01),("aft link, lower pivot",(1520.6,5205.0),W+.01),("white roller centre",(1671,5001.3),W+.045),("cross plate lower edge, front",(958,4722),0.0),("cross plate lower edge, aft",(1590,4843),W)):
        q=cam.planeX(*xy,X); print("   %-42s y %+.3f z %+.3f"%(n,q[1],q[2]))
    for f0,sf,nm in ((718,8,"24 mm"),(389,8,"13 mm"),(None,None,"free")):
        p,c,e,s,cs=n101(f0,sf); g=p[7:]; print("#### N101NX TBM 700C2, lens %s: cost %.2f %s camera x %.2f y %.2f z %.2f yaw %.0f pitch %.0f roll %.0f focal %.0f px (%.0f mm)"%(nm,c,cs,*p[:3],*np.degrees(p[3:6]),p[6],p[6]*36/1077)); print("  residuals px",e.round(1).tolist())
        print("  middle depth %.3f | bottom rear y %.3f nosing y %.3f (depth %.3f) z %.3f (relative to the middle nosing)"%(-g[0],g[1],g[2],g[2]-g[1],g[3]))
        cam=an.Cam(p[:7],538.5,403.5)
        for n,xy,X in (("front string: hinge axis (pulley)",(271.7,80),-.03),("front: bottom tread pivot",(556.7,622.7),-.03),("front link, upper pivot",(562.7,415),-.02),("front link, lower pivot",(676.7,714),-.02),("aft: middle tread pivot",(640,262.7),W),("aft: bottom tread pivot",(733.3,467.7),W)):
            q=cam.planeX(*xy,X); print("   %-36s y %+.3f z %+.3f"%(n,q[1],q[2]))
