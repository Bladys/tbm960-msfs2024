import numpy as np, sys
nan=np.nan
# native pixel readings, 1920x1080, video W8sqaZ-EyUo (TBM 850 N851TB, right side, on jacks)
# keys: F door front-lower corner, R dark door rear-lower corner, T tyre centre, H tyre height, W tyre width, X axle end, L lower TL pivot, A apex, U upper TL pivot, P aft-arm pin
ext={
898.55:dict(F=(1537,454.7),R=(690,454.7),T=(790.5,540),W=298,X=(803.8,542),L=(986.3,495.3),A=(1079.9,490.6)),
898.70:dict(F=(1524.5,446.9),R=(674.3,446.9),T=(775,532),W=301,X=(785,531.1),L=(969.1,487.5)),
898.80:dict(F=(1524.8,437.4),X=(782.3,524.3),L=(970,480.1),A=(1065.2,471.9)),
899.20:dict(F=(1527.6,417.9),R=(674.3,414.7),T=(805,567),W=296.6,X=(817.8,567.6),L=(994,502),A=(1090.8,483)),
899.40:dict(F=(1520.4,402.9),T=(819,594),H=302,X=(838.6,594.7),L=(1009.8,517.4),A=(1103.6,489.8)),
899.80:dict(F=(1509,380.4),R=(652.4,380.4),T=(867,648.5),W=294.9,X=(880,645.6),L=(1037.8,542.6),A=(1126.7,502),U=(1167,399)),
900.00:dict(F=(1493.1,371.5),T=(883.3,663.2),W=294.8,H=296,X=(899.7,667.6),L=(1048.4,555.5),A=(1132.8,505.1),U=(1169.3,400.5)),
900.40:dict(F=(1471.5,349),R=(615,349),T=(924,691.8),W=290,X=(941,695.5),L=(1075,564.5),A=(1150,502),U=(1172,396)),
900.60:dict(F=(1461.6,331.2),T=(951.3,701.6),W=282.3,H=292.3,X=(967.7,707.9),L=(1091.2,566.8),A=(1161.8,500),U=(1180.7,392.9)),
901.20:dict(F=(1455.3,315.9),T=(1029.4,739.9),W=279.7,H=288.5,X=(1049.6,746.8),L=(1146.6,586.8),A=(1205.8,508.7),U=(1209.6,402.8)),
901.80:dict(F=(1491.7,324.7),T=(1157.8,779.5),W=274.7,H=284.7,X=(1179.3,785.9),L=(1251.1,614.5),A=(1297.7,526.3),U=(1285.1,424.2),P=(1145.3,373.9)),
902.40:dict(F=(1571.1,336),T=(1329.8,808.5),W=270.9,H=282.2,X=(1354.4,814.8),L=(1397.2,637.2),A=(1428.7,540.2),U=(1403.5,443.1),P=(1256.1,416.7)),
903.00:dict(F=(1688.1,348.6),T=(1543.2,819.2),W=274.7,H=281,X=(1565.9,826.2),L=(1584.8,643.5),A=(1600,538.9),U=(1560.9,449.4),P=(1412.2,446.9)),
903.25:dict(F=(1785.1,347.4),T=(1683.1,818),W=282,H=283.5,X=(1708.3,826.2),L=(1712.1,638.4),A=(1722.1,532.6),U=(1664.2,448.2),P=(1525.6,454.5)),
903.40:dict(F=(1839.3,347.4),T=(1753,818.6),W=286,H=284.7,X=(1780.1,826.2),L=(1783.9,638.4),A=(1785.1,531.3),U=(1738.5,448.2),P=(1583.5,460.8)),
}
ret={
921.4:dict(F=(1787.2,270),R=(1300,302.4),T=(1765.6,523.3),W=166.3,H=158.8,X=(1777.4,524.9),L=(1771,422.3),A=(1772,358.6),U=(1741.8,311)),
922.2:dict(F=(1790.4,267.8),T=(1768.8,522.7),W=166.4,H=157.7,X=(1781.8,524.9),L=(1775.3,422.3),A=(1774.2,358.6),U=(1745,311)),
922.6:dict(F=(1789.8,261.3),R=(1304.7,297.9),T=(1699.3,533.2),W=163.2,H=157.6,X=(1709.9,536.6),L=(1715.4,437.8),A=(1736.5,375.6),U=(1712.1,323.5),P=(1625.5,323.5)),
923.0:dict(F=(1792,259.1),R=(1306.9,297.9),T=(1626.1,531.6),W=163.2,H=156.5,X=(1636.6,533.2),L=(1666.6,437.8),A=(1696.6,379),U=(1684.4,324.6),P=(1597.8,304.6)),
923.4:dict(F=(1792.5,255.7),R=(1304.1,297.9),T=(1560.5,514.4),W=162,H=157.6,X=(1569.3,515.5),L=(1621.5,424.5),A=(1657,377.8),U=(1654.8,311.2)),
923.8:dict(F=(1794.7,254.6),R=(1306.3,297.9),T=(1503.9,485),W=160,H=156.5,X=(1508.3,484.4),L=(1574.9,403.4),A=(1618.2,369),U=(1628.2,299)),
924.2:dict(F=(1799.1,256.7),R=(1311.8,294.5),T=(1451.7,442.1),W=159.8,H=157.6,X=(1456.1,442.1),L=(1541.6,378.8),A=(1588.2,346.7),U=(1608.2,284.5)),
924.6:dict(F=(1802.5,254.5),R=(1315.2,292.3),T=(1409,391),W=158.7,H=157.6,X=(1410.6,393.3),L=(1502.8,343.3),A=(1554.9,323.3)),
925.0:dict(F=(1804.7,256.2),R=(1311.8,294),X=(1370.7,332.8),L=(1472.8,298.4)),
}

for t,k,j in [(900.6,(1123.7,384.4),(1058.4,520.4)),(901.2,(1148.9,403.6),(1100.6,544.7)),(901.8,(1224.9,431.9),(1200.1,578.7)),(902.4,(1344.2,458.4),(1339.1,611.1)),(903.0,(1509.3,473.5),(1520.7,624.6)),(903.4,(1683.3,475.9),(1709.2,628.4))]:
    ext[t]['K']=k; ext[t]['J']=j
seqs=[ext,ret]
sig_px=[3.0,2.0]
G=['ox','oz','tz','yax','lx','ly','lz','ax','ay','az','ux','uy','uz','px','py','pz','yd','Ld','kx','kz','jx','jz']
g0=dict(ox=-.4,oz=.6,tz=2.3,yax=.15,lx=.17,ly=.125,lz=1.65,ax=.33,ay=.07,az=1.33,ux=.15,uy=.125,uz=.95,px=-.38,py=.06,pz=.9,yd=.35,Ld=2.8,kx=0.,kz=1.1,jx=0.,jz=1.63)
prior=dict(yax=(.15,.05),ly=(.125,.03),ay=(.07,.04),uy=(.125,.03),py=(.06,.05),yd=(.35,.12))
frames=[(s,t) for s in range(2) for t in sorted(seqs[s])]
nG=len(G); 
def unpack(v):
    g=dict(zip(G,v[:nG])); c=v[nG:nG+8].reshape(2,4); fr=v[nG+8:].reshape(-1,4); return g,c,fr
def cam(psi,phi,rho):
    r=np.array([np.cos(psi),np.sin(psi),0.]); d=np.array([np.sin(psi)*np.cos(phi),-np.cos(psi)*np.cos(phi),np.sin(phi)])
    w=np.cross(r,d); return np.cos(rho)*r+np.sin(rho)*w, -np.sin(rho)*r+np.cos(rho)*w, d
def proj(P,C,f,B):
    q=P-C; z=q@B[2]; return np.array([960+f*(q@B[0])/z,540+f*(q@B[1])/z]),z
def body(g,th,x,y,z): # body: x fwd, z = distance below pivot when leg vertical; th + = lower end aft
    c,s=np.cos(th),np.sin(th)
    return np.array([g['ox']+x*c-z*s, y, g['oz']-(x*s+z*c)]) 
def resid(v,full=False):
    g,c,fr=unpack(v); out=[]
    for (s,t),q in zip(frames,fr):
        o=seqs[s][t]; C=c[s,:3]; f=c[s,3]*1000; B=cam(*q[:3]); th=q[3]; sg=sig_px[s]
        pts=dict(F=np.array([0,g['yd'],0]),R=np.array([-g['Ld'],g['yd'],0]),T=body(g,th,0,0,g['tz']),X=body(g,th,0,g['yax'],g['tz']),L=body(g,th,g['lx'],g['ly'],g['lz']),A=body(g,th,g['ax'],g['ay'],g['az']),U=body(g,th,g['ux'],g['uy'],g['uz']),P=body(g,th,g['px'],g['py'],g['pz']),K=body(g,th,g['kx'],0,g['kz']),J=body(g,th,g['jx'],0,g['jz']))
        for k,P in pts.items():
            if k in o:
                p,z=proj(P,C,f,B); out+=list((p-np.array(o[k]))/sg)
        # tyre outline sizes: project top/bottom and front/rear points of the mid circle
        ctr=pts['T']
        if 'H' in o:
            a,_=proj(ctr+np.array([0,0,.5]),C,f,B); b,_=proj(ctr-np.array([0,0,.5]),C,f,B); out.append((np.hypot(*(a-b))-o['H'])/(sg*1.2))
        out.append(q[2]/0.05) # roll prior ~3deg
    for k,(m,sd) in prior.items(): out.append((g[k]-m)/sd)
    for s in range(2): out.append((c[s,3]-1.70)/0.25)
    return np.array(out)
v0=[g0[k] for k in G]+[-2.0,6.0,-.6,1.7, -2.0,10.8,-.6,1.7]
for s,t in frames:
    F=seqs[s][t]['F']; 
    # initial yaw/pitch so that F projects right
    C=np.array([-2.0,6.0 if s==0 else 10.8,-.6]); q=np.array([0,.35,0])-C
    psi=np.arctan2(q[0],-q[1])-np.arctan2(F[0]-960,1700); phi=np.arctan2(q[2],-q[1])+np.arctan2(F[1]-540,1700)
    th=np.radians(57 if t<899 else np.interp(t,[899,900,901.2,902.4,903.2,903.5],[54,38,19,1.9,-14,-14])) if s==0 else np.radians(np.interp(t,[921.4,922.2,922.6,923,923.4,923.8,924.2,924.6,925],[-14,-14,0,12,20,31,41,52,62]))
    v0+=[psi,phi,0.,th]
v=np.array(v0,float)
def jac(v,r0):
    J=np.zeros((len(r0),len(v)))
    for i in range(len(v)):
        h=1e-6*max(1,abs(v[i])); w=v.copy(); w[i]+=h; J[:,i]=(resid(w)-r0)/h
    return J
lam=1e-2; r=resid(v); c=r@r
for it in range(300):
    J=jac(v,r); Hm=J.T@J; gr=J.T@r
    while True:
        dv=-np.linalg.solve(Hm+lam*np.diag(np.diag(Hm)+1e-9),gr); vn=v+dv; rn=resid(vn); cn=rn@rn
        if cn<c: lam=max(lam/5,1e-9); break
        lam*=4
        if lam>1e12: break
    if lam>1e12: break
    done=abs(c-cn)<1e-9*c; v,r,c=vn,rn,cn
    if done: break
J=jac(v,r); cov=np.linalg.pinv(J.T@J); dof=len(r)-len(v); s2=c/dof
g,cc,fr=unpack(v); sd=np.sqrt(np.diag(cov)*max(s2,1))
print("iterations",it,"chi2",round(c,1),"obs",len(r),"params",len(v),"red chi2",round(s2,2))
for i,k in enumerate(G): print(f"{k:4s} {v[i]: .3f} +/- {sd[i]:.3f}")
print("cam ext",cc[0].round(2),"cam ret",cc[1].round(2))
print("leg angle (deg, + = lower end aft of the perpendicular to the door lower edge)")
i0=nG+8
for j,(s,t) in enumerate(frames): print(s,t,round(np.degrees(fr[j,3]),1),"+/-",round(np.degrees(sd[i0+4*j+3]),1))

import json
np.save('sol.npy',v)
print('chrome axis lean vs pivot-axle line (deg, + lower end fwd):',round(float(np.degrees(np.arctan2(g['jx']-g['kx'],g['jz']-g['kz']))),2),' visible chrome',round(g['jz']-g['kz'],3))
sl=(g['jx']-g['kx'])/(g['jz']-g['kz']); print('axis x at pivot height',round(g['kx']-sl*g['kz'],3),' at axle height',round(g['kx']+sl*(g['tz']-g['kz']),3))
print('upper link',round(float(np.hypot(g['ax']-g['ux'],g['az']-g['uz'])),3),'lower link',round(float(np.hypot(g['ax']-g['lx'],g['az']-g['lz'])),3))
# solve extra frames: door F (and R) fix the camera pan/tilt; tyre outline gives theta
def solve(s,F,R,T=None,X=None,th0=1.4):
    C=cc[s,:3]; f=cc[s,3]*1000; q=np.array([0,g['yd'],0])-C
    p=np.array([np.arctan2(q[0],-q[1])-np.arctan2(F[0]-960,f),np.arctan2(q[2],-q[1])+np.arctan2(F[1]-540,f),0.,th0])
    def rr(p):
        B=cam(*p[:3]); o=[]
        o+=list(proj(np.array([0,g['yd'],0]),C,f,B)[0]-np.array(F))
        if R is not None: o+=list(proj(np.array([-g['Ld'],g['yd'],0]),C,f,B)[0]-np.array(R))
        else: o.append(p[2]*500)
        P=body(g,p[3],0,0,g['tz'])
        if T is not None: o+=list((proj(P,C,f,B)[0]-np.array(T)))
        if X is not None: o+=list((proj(body(g,p[3],0,g['yax'],g['tz']),C,f,B)[0]-np.array(X)))
        return np.array(o)
    for _ in range(60):
        r=rr(p); J=np.array([(rr(p+np.eye(4)[i]*1e-6)-r)/1e-6 for i in range(4)]).T
        d=np.linalg.lstsq(J,-r,rcond=None)[0]; p=p+np.clip(d,-.2,.2)
        if np.abs(d).max()<1e-9: break
    P=body(g,p[3],0,0,g['tz'])
    return round(float(np.degrees(p[3])),1),'resid px',round(float(np.sqrt(np.mean(rr(p)**2))),1),'tyre centre x,z (door frame, D):',round(float(P[0]),2),round(float(P[2]),2)
print('ext 14:58.45',solve(0,(1546,458),None,X=(794.4,482.8)))
print('ret 15:25.3',solve(1,(1804.7,254),(1315.2,294),T=(1342.9,283)))
print('ret 15:26.2 pause',solve(1,(1802.6,264.6),(1312.5,298.4),T=(1331.8,257.4)))
