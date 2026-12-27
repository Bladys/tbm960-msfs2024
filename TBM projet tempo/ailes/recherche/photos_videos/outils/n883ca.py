"""N883CA (TBM 850, left side, flaps at LANDING) : camera from the two front cabin windows and the three wheels ; then side profile of the split fairings in aircraft axes,
 turned back by 34 deg to UP with the common axis, compared with the N700EL profile (turned back by 10 deg).   frame : arm (m), Y right +, z up"""
import sys; sys.dont_write_bytecode=True
O_='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/'; sys.path.insert(0,O_)
import numpy as np, n700el as N
from scipy.optimize import least_squares
A=N.A; W,H=3200,2142
WIN=[(5.155,(1397.,1158.6)),(5.7675,(1558.,1165.))]
def mk(F0):
    def proj(p,X): d=(np.atleast_2d(X)-p[:3])@N.rot(p[3:6]).T; F=F0*np.exp(p[6]); return np.c_[W/2+F*d[:,0]/d[:,2],H/2-F*d[:,1]/d[:,2]]
    def res(x):
        p=x[:7]; zw,zn,da=x[7:10]; r=[]
        for a,uv in WIN: r+=list((proj(p,[[a+da,-.625,2.116]])[0]-uv)/np.array([1.,1.]))
        n=proj(p,[[2.275,0.,zn]])[0]-(650.7,1632.9); r+=[n[0]/1.,n[1]/2.]
        g=proj(p,[[5.189,-1.937,zw]])[0]-(1339.,1643.7); d=proj(p,[[5.189,1.937,zw]])[0]-(1496.9,1622.3); r+=[g[0]/1.,g[1]/2.,d[0]/1.,d[1]/3.]
        r+=[(zw-.23)/.1,(zn-.19)/.1,x[6]/.02,da/.01]; return np.array(r,float)
    def plan(p,uv,Y): F=F0*np.exp(p[6]); d=np.array([(uv[0]-W/2)/F,-(uv[1]-H/2)/F,1.])@N.rot(p[3:6]); t=(Y-p[1])/d[1]; q=p[:3]+t*d; return np.array([q[0],q[2]])
    return proj,res,plan
T={'OUTER':(5.05,dict(fwd=[('joint at the gap',(1278.6,1342.2)),('rear edge low',(1278.3,1364.1)),('tie-down ring centre (Y 4.33)',(1268.1,1368.8))],rail=[('large hole',(1294.5,1348.8)),('small hole',(1302.9,1355.1))],
      aft=[('front edge top',(1313.,1354.9)),('front edge low',(1302.9,1371.7)),('strip front top',(1339.9,1351.4)),('rear low corner',(1362.3,1413.6)),('rear tip',(1385.5,1402.5)),('strip screw 1',(1343.9,1363.)),('strip screw 2',(1359.1,1378.7))])),
   'MIDDLE':(2.85,dict(fwd=[('screw 1',(1346.5,1414.3)),('screw 2',(1375.2,1413.9)),('joint at the gap',(1403.4,1411.2)),('rear edge low',(1403.8,1434.))],rail=[],
      aft=[('front edge top',(1443.2,1429.)),('front edge low',(1436.5,1443.5)),('screw 3',(1514.9,1468.9)),('rear low corner',(1509.5,1491.6)),('rear tip',(1532.7,1480.8))])),
   'ROOT':(.81,dict(fwd=[('nose',(1423.4,1473.6)),('low edge end',(1564.,1493.1))],rail=[('light spot',(1557.8,1490.8))],
      aft=[('front edge top',(1566.1,1493.1)),('front edge low',(1558.3,1509.5)),('rear low corner',(1636.7,1560.6)),('rear tip',(1659.4,1542.3)),('flap TE',(1656.,1540.))]))}
if __name__=='__main__':
    for F0 in (40680.,62640.):
        proj,res,plan=mk(F0); best=None
        for yw in (np.pi-.2,np.pi,np.pi+.2):
            for pt in (0,.03):
                f=np.array([-np.sin(yw)*np.cos(pt),-np.cos(yw)*np.cos(pt),-np.sin(pt)]); c=np.array([5.5,0,1.5])-F0/255*f; q=least_squares(res,np.r_[c,yw,pt,0,0,.23,.19,0],x_scale=[1,5,1,.02,.02,.02,.01,.05,.05,.01],max_nfev=400)
                if best is None or q.cost<best.cost: best=q
        x=best.x; p=x[:7]; print('\nF0 %.0f cost %.2f camera arm %.1f Y %.1f z %.2f yaw-180 %.2f pitch %.2f roll %.2f F ratio %.3f wheel z %.3f %.3f window shift %.3f'%(F0,best.cost,*p[:3],np.degrees(p[3])-180,*np.degrees(p[4:6]),np.exp(p[6]),*x[7:10])); print(' residuals',np.round(res(x),1).tolist())
        for k,(y,d) in T.items():
            O0,zt0=N.axe(y,0.); s=A.section(y,6.5,2.0,0.)[1]; o=np.argsort(s[0]); te=A.TE(y)
            nm='joint at the gap' if k!='ROOT' else 'low edge end'; uv=dict(d['fwd'])[nm]; aj=plan(p,uv,-y-.0); zs=np.interp(aj[0],s[0][o],s[1][o]); dz=aj[1]-zs
            if k=='ROOT': dz=np.mean(DZ)
            else: DZ=(DZ if k!='OUTER' else [])+[dz]
            Ox=np.array([O0[0],O0[1]+dz]); zt=zt0+dz; print('%s |Y| %.2f wing height offset %.3f axis arm %.3f'%(k,y,dz,Ox[0]))
            for n,uv in d['fwd']+d['rail']:
                yy=y if 'Y 4.33' not in n else 4.33; q=plan(p,uv,-yy); print('   FIXED  %-30s arm %.3f (a %.1f) z-zTE %.3f  h above axis %.3f'%(n,q[0],43.25-q[0]/.0254,q[1]-zt,q[1]-Ox[1]))
            for n,uv in d['aft']:
                q=plan(p,uv,-y); u=[N.tourne(q,Ox,-t)[0] for t in (31.,34.,37.)]; print('   MOVING %-30s LDG arm %.3f h %.3f | UP(-34) arm %.3f (a %.1f) h %.3f z-zTE %.3f   [-31: %.3f/%.3f  -37: %.3f/%.3f]'%(n,q[0],q[1]-Ox[1],u[1][0],43.25-u[1][0]/.0254,u[1][1]-Ox[1],u[1][1]-zt,u[0][0],u[0][1]-Ox[1],u[2][0],u[2][1]-Ox[1]))
            a=dict(d['aft']); 
            for m,n in (('rear low corner','front edge low'),('front edge low','front edge top')):
                q1=plan(p,a[m],-y); q0=plan(p,a[n],-y); v=q1-q0; print('   direction %s -> %s : %.1f deg from horizontal (aft down +), length %.3f'%(n,m,np.degrees(np.arctan2(-v[1],v[0])),np.hypot(*v)))
