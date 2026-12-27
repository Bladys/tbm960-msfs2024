"""Pose of two photos of N330KT (TBM 960 s/n 1524), doors open, from official drawing points; solves the opening angle of both doors.
Frame (m): X = arm (aft +), Y = left +, Z = above crown line (crown = 0, down negative)."""
import numpy as np, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
ZS=np.array([0,.03,.095,.19,.38,.60,.81,1.0,1.20,1.33,1.427,1.50,1.56,1.60,1.62]); HW=np.array([0,.25,.455,.55,.62,.65,.661,.65,.62,.59,.535,.46,.36,.22,0])
XA=np.array([3.0,5.9,6.6,7.15,8.05]); FA=np.array([.96,.96,.93,.90,.763])/.96
def Ysec(X,Z): return float(np.interp(Z+1.62,ZS,HW)*np.interp(X,XA,FA))
YH=0.335; ZH=-0.045                                  # hinge line of the cabin door
W=[(4.842,5.112),(5.456,5.725)]; ZT,ZB=-.197,-.513; ZM=(ZT+ZB)/2
def fix():
    P={}
    for i,(a,b) in enumerate(W):
        P['W%d_f'%(i+1)]=(a,None,ZM); P['W%d_a'%(i+1)]=(b,None,ZM); P['W%d_t'%(i+1)]=((a+b)/2,None,ZT); P['W%d_b'%(i+1)]=((a+b)/2,None,ZB)
    P.update(CF1=(5.900,None,-.355),CF2=(5.900,None,-.62),CF3=(5.900,None,-.95),CA1=(6.986,None,-.355),CA2=(6.986,None,-.62),CA3=(6.986,None,-.95),
      HM=(6.44,YH,ZH),HF=(6.05,YH,ZH),HA=(6.84,YH,ZH),PT=(4.437,None,-.174),PA=(4.637,None,-.42),PA2=(4.637,None,-.30),FIN=(10.687,.03,1.763),SP=(.415,0,-.93),CR=(5.45,.12,-.004))
    return {k:np.array([v[0],Ysec(v[0],v[2]) if v[1] is None else v[1],v[2]]) for k,v in P.items()}
F=fix()
# measures: name -> ('p',x,y,sigma) or ('l',x1,y1,x2,y2,sigma)
Z1=dict(W1_f=('l',454.0,346.5,452.0,369,.6),W1_a=('l',477.0,348,474.6,370,.6),W1_t=('l',457,344.8,474,345.2,.6),W1_b=('l',455,373.5,471,373.6,.6),
 W2_f=('l',507.6,349,505.2,372,.6),W2_a=('l',530.3,350,529.0,372,.6),W2_t=('l',511,345.8,527,346.3,.6),W2_b=('l',509,375.7,525,376.0,.6),
 CF1=('l',546.6,350,544.6,372,1.0),CF2=('l',544.6,372,543.0,395,1.0),CF3=('l',542.4,405,541.4,430,1.2),CA1=('l',649.4,350,648.2,370,1.0),CA2=('l',648.0,372,646.2,398,1.0),CA3=('l',645.8,405,645.3,430,1.2),
 HM=('l',560,334.3,645,337.0,.8),PT=('l',413,341.6,430,341.9,1.0),PA=('l',435.6,348,434.4,364,.8),PA2=('l',435.6,346,434.8,360,.8))
Z1w=dict(NW=('p',260.5,513,1.5),ML=('p',417.5,551.5,2),MR=('p',533,506.5,1.5))
R1=dict(W1_f=('l',511.8,343,515.8,363,.6),W1_a=('l',530.7,351,532.8,362,.6),W1_t=('l',515,339.2,523,339.2,.6),W1_b=('l',521,370.1,530,370.1,.6),
 W2_f=('l',547.0,342,551.6,364,.6),W2_a=('l',564.2,351,566.6,364,.6),W2_t=('l',549,339.8,556,339.8,.6),W2_b=('l',555,370.7,564,370.7,.6),
 CF1=('l',572.6,350,576.2,363,.8),CF2=('l',577.3,370,578.7,385,.8),CF3=('l',579,396,578,416,1.0),CA1=('l',622.8,351.1,625.6,362.2,.8),CA2=('l',626.8,374,627.8,393,.8),CA3=('l',627.7,398,626.5,414,1.0),
 HM=('l',562.8,327.8,605,331.3,.8),PT=('l',473,334,487,334,1.0),PA=('l',504.0,362,505.0,376,.8),FIN=('p',732.5,209.8,.8),SP=('p',65,435.6,.8),CR=('l',480,317.3,550,321.6,1.0))
R1w=dict(NW=('p',256.5,584,1.5),ML=('p',636.5,558.5,2),MR=('p',344,523,2))
# raised cabin door: corners of the free (lower) skin edge ; hooks
Z1d=dict(DF=('p',527.7,272.3,.8),DA=('l',528,272.5,625,287.4,.6),K1=('x',555,None,1.2),K2=('x',588.5,None,1.2),K3=('x',617.5,None,1.2))
R1d=dict(DF=('p',650.2,266.9,1.5),DA=('l',666.1,273.9,692.8,285.6,.8))
# raised pilot door
Z1p=dict(QA=('l',297.6,355,298.1,381,.8),QA2=('l',297.6,355,298.1,381,.8),QT=('l',315,348.9,325,348.0,.8),QS=('l',330.8,351.2,361.5,369.2,.8),QH=('l',363.8,376.2,366.9,408.5,1.0))
R1p=dict(QA=('l',493.0,352,484.5,388,.8),QA2=('l',493.0,352,484.5,388,.8),QS=('l',484.5,341.8,456,367,1.0),QH=('l',451.3,379,451.5,425,1.0))
CX=[500,500]; CY=[319.5,319.5]
def cam(q,X):
    f=np.exp(q[6])*1000; Y=Rot.from_rotvec(q[:3]).as_matrix()@(np.atleast_2d(X)-q[3:6]).T; return np.stack([500+q[7]+f*Y[0]/Y[2],319.5+q[8]+f*Y[1]/Y[2]],1)
def look(pos,tgt):
    f=np.array(tgt,float)-pos; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); d=np.cross(f,r); return np.vstack([r,d,f])
def r1(m,u):
    if m[0]=='p': return [(u[0]-m[1])/m[3],(u[1]-m[2])/m[3]]
    if m[0]=='x': return [(u[0]-m[1])/m[3]]
    a=np.array(m[1:3]); b=np.array(m[3:5]); t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]]); return [float((u-a)@n)/m[5]]
def rotx(P,phi,yh,zh):
    """cabin door: rotation about the hinge line, phi>0 lifts the free edge outboard and up."""
    y,z=P[1]-yh,P[2]-zh; c,s=np.cos(phi),np.sin(phi); return np.array([P[0],yh+c*y-s*z,zh+s*y+c*z])
AX0=np.array([3.844,0,-.72]); AX1=np.array([3.874,0,-1.02])
def pil(P,psi,dx,dy):
    a0=AX0+[-dx,Ysec(3.844,-.72)-dy,0]; a1=AX1+[-dx,Ysec(3.874,-1.02)-dy,0]; k=(a0-a1)/np.linalg.norm(a0-a1); return a0+Rot.from_rotvec(-k*psi).apply(P-a0)   # opens aft edge to +Y (left)
D0=dict(DF=(5.900,-1.266),DA=(6.986,-1.266),K1=(6.17,-1.25),K2=(6.54,-1.25),K3=(6.85,-1.25))
Q0=dict(QA=(4.637,-.30),QA2=(4.637,-.55),QT=(4.45,-.174),QS=(4.07,-.352),QH=(3.86,-.88))
# v: cam1 9, cam2 9, zn, zml, zmr, phi, dyb, psi, kY, dx, dy
def unpack(v): return v[:9],v[9:18],dict(zip(('zn','zl','zr','phi','dyb','psi','kY','dx','dy'),v[18:]))
def res(v,full=False):
    c1,c2,o=unpack(v); out=[]; log=[]
    for tag,c,A,B,Dd,Pp in (('rear',c1,Z1,Z1w,Z1d,Z1p),('front',c2,R1,R1w,R1d,R1p)):
        for k,m in A.items():
            X=F[k].copy(); X[1]*=o['kY'] if k not in('FIN','SP') else 1; e=r1(m,cam(c,X)[0]); out+=e; log.append((tag,k,e))
        for k,m in B.items():
            X={'NW':(2.275,0,o['zn']),'ML':(5.19,1.937,o['zl']),'MR':(5.19,-1.937,o['zr'])}[k]; e=r1(m,cam(c,X)[0]); out+=e; log.append((tag,k,e))
        for k,m in Dd.items():
            a,z=D0[k]; X=rotx(np.array([a,(Ysec(a,z)+o['dyb'])*o['kY'],z]),o['phi'],YH*o['kY'],ZH); e=r1(m,cam(c,X)[0]); out+=e; log.append((tag,k,e))
        for k,m in Pp.items():
            a,z=Q0[k]; X=pil(np.array([a,Ysec(a,z)*o['kY'],z]),o['psi'],o['dx'],o['dy']); e=r1(m,cam(c,X)[0]); out+=e; log.append((tag,k,e))
    pri=[(o['zn']+2.30)/.06,(o['zl']+2.30)/.05,(o['zr']+2.30)/.05,o['dyb']/.02,(o['kY']-1)/.03,(o['dx']-.03)/.03,(o['dy']-.03)/.03,c1[7]/4,c2[7]/4,c1[8]/8,c2[8]/8]
    if full: return log,o,c1,c2
    return np.array(out+pri)
def init(phi=1.75,psi=1.6):
    p1=np.array([11.5,11.5,-.6]); p2=np.array([-2.5,9.5,-.2])
    c=[]
    for pos,t,f in ((p1,(5.2,0,-.9),1400),(p2,(5.0,0,-.9),1400)): c+=[*Rot.from_matrix(look(pos,t)).as_rotvec(),*pos,np.log(f/1000),0,0]
    return np.array(c+[-2.3,-2.3,-2.3,phi,0,psi,1,.03,.03])
if __name__=='__main__':
    best=None
    sc=np.array([.01,.01,.01,.3,.3,.3,.05,2,4]*2+[.03,.03,.03,.05,.01,.05,.01,.01,.01])
    for d1 in (9,13,18):
        for d2 in (9,13,18):
            v=init(); v[3:6]=[5.2+d1*.6,d1*.8,-.6]; v[0:3]=Rot.from_matrix(look(v[3:6],(5.2,0,-.9))).as_rotvec(); v[12:15]=[5.0-d2*.72,d2*.69,-.3]; v[9:12]=Rot.from_matrix(look(v[12:15],(5.0,0,-.9))).as_rotvec(); v[6]=v[15]=np.log(d1*.12); v[15]=np.log(d2*.12)
            try: r=least_squares(res,v,x_scale=sc,loss='soft_l1',f_scale=3,max_nfev=800)
            except Exception as e: print(d1,d2,e); continue
            if best is None or r.cost<best.cost: best=r
            print(d1,d2,'cost %.1f'%r.cost,'phi %.1f psi %.1f'%(np.degrees(r.x[21]),np.degrees(r.x[23])))
    r=least_squares(res,best.x,x_scale=sc,loss='soft_l1',f_scale=2,max_nfev=2000); log,o,c1,c2=res(r.x,True)
    J=r.jac; C=np.linalg.pinv(J.T@J); s2=max(1,2*r.cost/max(1,len(r.fun)-len(r.x))); sd=np.sqrt(np.diag(C)*s2)
    print('cost',r.cost,'n',len(r.fun),'par',len(r.x))
    for n,c in (('rear',c1),('front',c2)): print(n,'camera pos',c[3:6].round(2),'f px %.0f'%(np.exp(c[6])*1000),'dcx %.1f dcy %.1f'%(c[7],c[8]))
    for i,k in enumerate(('zn','zl','zr','phi','dyb','psi','kY','dx','dy')):
        f=57.2958 if k in('phi','psi') else 1; print('%-4s %8.3f +- %.3f'%(k,r.x[18+i]*f,sd[18+i]*f))
    for t,k,e in log: print(t,k,np.round(e,2))
    o=dict(o); 
    for nm,a in (('fwd',5.9),('aft',6.986)):
        P=np.array([a,(Ysec(a,-1.266)+o['dyb'])*o['kY'],-1.266]); Q=rotx(P,o['phi'],YH*o['kY'],ZH); ch=np.hypot(P[1]-YH*o['kY'],P[2]-ZH)
        print(nm,'closed corner',P.round(3),'open corner',Q.round(3),'chord %.3f'%ch,'closed chord from vertical %.1f deg'%np.degrees(np.arctan2(P[1]-YH*o['kY'],ZH-P[2])),'open elevation %.1f deg'%np.degrees(np.arctan2(Q[2]-ZH,Q[1]-YH*o['kY'])))
    np.save('pose_portes.npy',r.x)
