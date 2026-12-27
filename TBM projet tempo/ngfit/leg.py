import numpy as np
from pts import load
C,R,f,al,be,p=load(); D=p[9]; zN=p[11]
P=np.load('pts.npy',allow_pickle=True).item()
n=lambda k:P[k]/1000/D
def proj(X):
    q=(np.array(X)*D-C)@R.T; return np.array([f*q[0]/q[2]+1920,f*q[1]/q[2]+1080,q[2]])
# leg model (TBM 850 jack video), D units, leg frame: x fwd, z down from hinge
ez=np.array([0.06,1.0]); ez/=np.linalg.norm(ez)
def leg(s,lam,wheel=(0,zN/D)):
    U=np.array([.081,.990]); A=np.array([-.433,.954]); W0=np.array([0,2.315]); L0=np.array([.119,1.682])
    W=W0-s*ez; L=L0-s*ez; m=(U+L)/2; h=np.linalg.norm(L-U)/2; dirn=(L-U)/np.linalg.norm(L-U); nrm=np.array([dirn[1],-dirn[0]]); ap=m+nrm*np.sqrt(.378**2-h*h)
    c,sn=np.cos(lam),np.sin(lam); T=lambda q:np.array([q[0]*c+q[1]*sn, q[0]*sn-q[1]*c]); off=np.array(wheel)-T(W)
    g=lambda q:T(q)+off
    return dict(hinge=g(np.zeros(2)),up=g(U),lo=g(L),apex=g(ap),aft=g(A),wheel=g(W),axis=(T(ez)))
aft=(n('pinCap')+n('pinCapB'))/2
best=None
for s in np.arange(.25,.50,.0025):
    for lam in np.radians(np.arange(5,22,.1)):
        g=leg(s,lam); e=np.hypot(g['aft'][0]-aft[0],g['aft'][1]-aft[2])**2
        # apex: front surface point = centre + r (facing camera, slightly below); barrel radius ~0.03 D
        a=n('apW1'); vv=np.array([C[0]/D-g['apex'][0],C[2]/D-g['apex'][1]]); vv/=np.linalg.norm(vv); q=g['apex']+0.032*vv; e+=np.hypot(q[0]-a[0],q[1]-a[2])**2
        if best is None or e<best[0]: best=(e,s,lam)
e,s,lam=best; g=leg(s,lam); print('fit s=%.3f D lean hinge-axle %.1f deg, strut axis lean %.1f deg, err %.4f D'%(s,np.degrees(lam),np.degrees(np.arctan2(g['axis'][0],-g['axis'][1])),np.sqrt(e/2)))
for k,v in g.items(): print('  %-6s x %.3f z %.3f D   (mm @361: %.0f %.0f)'%(k,*v,*(v*361)))
print('chrome visible',.533-s,'D')
print('obs aft',aft.round(3),'apex front',n('apW1').round(3),'lower link end',n('lkBL').round(3),'plug',n('plug').round(3))
b1,b2=n('bolt1'),n('bolt2'); print('bolt line lean',np.degrees(np.arctan2(b2[0]-b1[0],b1[2]-b2[2])))
# doors
for side,front,aftuv in(('L','dLfbo',(2166,788)),('R','dRfbo',(1809,800))):
    q=n(front)
    for Ld in (2.8,2.96,3.1):
        best=None
        for sl in np.arange(-3,9,.05):
            for dy in np.arange(-.15,.15,.005):
                X=q+np.array([-Ld*np.cos(np.radians(sl)),dy,-Ld*np.sin(np.radians(sl))]); uv=proj(X); e=np.hypot(uv[0]-aftuv[0],uv[1]-aftuv[1])
                if best is None or e<best[0]: best=(e,sl,X)
        print('door',side,'front corner',q.round(3),'len',Ld,'aft end %.2f deg lower, y_aft %.3f z %.3f'%(best[1],best[2][1],best[2][2]))
for a,b in(('dLhinge','dLfbo'),('dLfl1','dLfbo'),('dRfl1','dRfbo'),('dLfl2','dLfbi'),('dRfl2','dRfbi')):
    d=n(b)-n(a); print(a,b,'len %.3f D  tilt from vertical %.1f deg'%(np.linalg.norm(d),np.degrees(np.arctan2(d[1],-d[2]))))
print(); print('TABLE in tyre diameters (x fwd of wheel centre, y left, z above ground)')
print('; '.join('%s %.3f %.3f %.3f'%(k,*n(k)) for k in P))
