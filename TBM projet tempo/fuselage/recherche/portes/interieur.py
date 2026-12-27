import io,contextlib,sys,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
with contextlib.redirect_stdout(io.StringIO()):
    import pose4 as q
    from pose3 import Ysec
kY=.985
zz=np.linspace(-.012,-1.42,240)
CUR={}
def liner(arm,Z,t):                                   # half width of the inner liner: offset curve of the skin section, t metres inside
    if arm not in CUR:
        y=np.array([Ysec(arm,z)*kY for z in zz]); dy=np.gradient(y,zz); n=np.stack([np.ones_like(dy),-dy],1); CUR[arm]=(y,n/np.linalg.norm(n,axis=1)[:,None])
    y,n=CUR[arm]; yy=y-t*n[:,0]; z2=zz-t*n[:,1]; o=np.argsort(z2); return float(np.interp(Z,z2[o],yy[o]))
def proj(c,X,w,h):
    f=np.exp(c[6])*1000; Y=q.rmat(c[:3])@(np.asarray(X,float)*np.array([1,-1,1])-c[3:6]).T; z=np.where(Y[2]>.05,Y[2],.05); return np.stack([w/2+c[7]+f*Y[0]/z,h/2+c[8]+f*Y[1]/z],1)
def ray(c,u,w,h):
    f=np.exp(c[6])*1000; d=q.rmat(c[:3]).T@np.array([(u[0]-w/2-c[7])/f,(u[1]-h/2-c[8])/f,1.]); return c[3:6]*[1,-1,1],d*[1,-1,1]
def look(p,t):
    d=np.array(t,float)-p; d/=np.linalg.norm(d); r=np.cross(d,[0,0,1]); r/=np.linalg.norm(r); return np.stack([r,np.cross(d,r),d])
if __name__=='__main__':
    w,h=1989,930
    PT=[('win aft edge',6.500,-.335,1328,418,'x'),('win aft edge hi',6.500,-.25,1314,378,'x'),('win aft edge lo',6.500,-.42,1339,460,'x'),('win fwd edge',6.214,-.335,1388,415,'x'),('win fwd lo',6.214,-.42,1401.5,470,'x'),('win fwd hi',6.214,-.25,1366,365,'x'),
        ('holeF1',6.000,-.581,1501,628,'xy'),('holeF2',6.086,-.589,1463.5,620,'xy'),('hole mid',6.613,-.583,1297,562,'xy'),('hole aft',6.93,-.586,1249,550,'xy'),
        ('joint',5.900,-.62,1549.7,600,'x'),('joint',5.900,-.50,1547.5,540,'x'),('joint',5.900,-.40,1537,488,'x'),('joint',5.900,-.30,1518,425,'x'),('joint',5.900,-.20,1490,355,'x'),
        ('next win aft edge',5.731,-.335,1720,360,'x'),('next win aft lo',5.731,-.42,1745,455,'x'),
        ('top joint fwd corner',5.900,'top',1286,174,'xy'),('top joint aft corner',6.990,'top',1138,318,'xy')]
    def X3(p,v):
        t,yt,zt=v[9],v[10],v[11]
        if p[2]=='top': return (p[1],yt,zt)
        return (p[1],liner(p[1],p[2],t),p[2])
    def res(v,log=None):
        U=proj(v[:9],np.array([X3(p,v) for p in PT]),w,h); r=[]
        for p,u in zip(PT,U):
            s=3. if p[0].startswith(('hole','top')) else 4.
            if 'x' in p[5]: r.append((u[0]-p[3])/s)
            if 'y' in p[5]: r.append((u[1]-p[4])/s)
            if log is not None: log.append('%s(%.1f,%.1f)'%(p[0],u[0]-p[3],u[1]-p[4]))
        return np.array(r+[v[7]/15,v[8]/200,(v[9]-.045)/.01,(v[10]-.31)/.02,(v[11]+.085)/.02])
    best=None
    for x0 in (3.6,4.2,4.8):
        for f in (700,1000,1400):
            R=look(np.array([x0,0,-.45]),(6.8,0,-.55)); c0=np.r_[Rot.from_matrix(R).as_rotvec(),x0,0,-.45,np.log(f/1000),0,0,.045,.31,-.085]
            r=least_squares(res,c0,x_scale=[.02]*3+[.2]*3+[.1,5,50,.01,.02,.02],loss='soft_l1',f_scale=2,max_nfev=400)
            if best is None or r.cost<best.cost: best=r
    v=best.x; log=[]; res(v,log); print('cost %.2f'%best.cost,'camera arm %.3f right %.3f Z %.3f  f %.0f px dcx %.1f dcy %.1f  liner t %.3f top joint left %.3f Z %.3f'%(v[3],v[4],v[5],np.exp(v[6])*1000,v[7],v[8],v[9],v[10],v[11])); print(' '.join(log)); np.save('interieur.npy',v)
