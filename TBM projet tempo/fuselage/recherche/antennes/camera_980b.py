from camera_980 import *
b=fit(K); p=b.x
def sz(u,v,z,x0=8,y0=-.1): return least_squares(lambda q:proj(p,(q[0],q[1],z))-np.array([u,v]),[x0,y0]).x
def sx(u,v,x): return least_squares(lambda q:proj(p,(x,q[0],q[1]))-np.array([u,v]),[-.1,0]).x
def sy(u,v,y,x0=8): return least_squares(lambda q:proj(p,(q[0],y,q[1]))-np.array([u,v]),[x0,0]).x
print('ELT tip, arm 8.443:',np.round(sx(1068.3,832.8,8.443),3),' z .293:',np.round(sz(1068.3,832.8,.293),3))
# iris on the correlated errors: refit with random subsets
rng=np.random.default_rng(2); E=[];T=[];X=[]
for k in range(60):
    idx=rng.choice(len(K),17,replace=False); D=[K[i] for i in idx]
    try:
        q=least_squares(res,p,args=(D,),loss='soft_l1',f_scale=5,x_scale=[.1,.1,.1,30,100,100,.01]).x
        f=lambda u,v,x:least_squares(lambda w:proj(q,(x,w[0],w[1]))-np.array([u,v]),[-.1,0]).x
        E.append(f(1154.3,925.7,8.13)); T.append(f(1068.3,832.8,8.443))
        X.append(least_squares(lambda w:proj(q,(w[0],w[1],-1.60))-np.array([2036.8,1420.5]),[4,-.3]).x)
    except Exception as e: pass
E=np.array(E);T=np.array(T);X=np.array(X)
print('ELT flange (arm 8.13) y,z median',np.round(np.median(E,0),3),'sd',np.round(E.std(0),3))
print('ELT tip (arm 8.443) y,z median',np.round(np.median(T,0),3),'sd',np.round(T.std(0),3))
print('lower right XPDR arm,y median',np.round(np.median(X,0),3),'sd',np.round(X.std(0),3))
# TAS blades : outer (right) blade foot front/rear, left blade
for n,u,v,z in [('TAS right blade foot front',1628.3,914.4,0.02),('TAS right blade foot rear',1599.4,915.6,0.02),('TAS right blade top front',1618.9,893.9,0.09),('TAS right blade top rear',1598.9,893.9,0.09),('TAS left blade top front',1631.7,888.3,0.09),('TAS left blade top rear',1611.7,888.3,0.09),('TAS base front apex',1641.7,908,0.005),('TAS base rear apex',1596.1,917,0.005),
                 ('Iridium front',1510,906,0.012),('Iridium rear',1481,911,0.012),('Iridium near edge',1494,914.5,0.0),('Iridium far edge',1497,900.5,0.02),
                 ('XPDR base front',1821,922,0.0),('XPDR base rear',1797,921,0.0),('XPDR tip',1801.5,898,0.09),
                 ('COM2 base front',1443,905.5,0.0),('COM2 base rear',1416,908.5,0.0),('COM2 tube front',1402,837.5,0.255),('COM2 tube rear end',1349,838,0.255)]:
    print('  %-28s arm %.3f y %+.3f (z %.3f given)'%((n,)+tuple(sz(u,v,z,6,0))+(z,)))
