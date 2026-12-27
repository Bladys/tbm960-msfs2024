import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
from riat import *
x=np.load(OUT+(sys.argv[1] if len(sys.argv)>1 else 'riat_cam.npy')); cam=x[:7]; z0,fg,fd=x[7:10]
def rayon(uv): F=np.exp(cam[6]); d=np.array([(uv[0]-W/2)/F,-(uv[1]-H/2)/F,1.0]); return cam[:3],d@rot(cam[3:6])
def surf(uv,dz=0.,sup=False):
    z=1.2; C,d=rayon(uv)
    for _ in range(80):
        q=C+(z-C[2])/d[2]*d; y=abs(q[1]); f=fg if q[1]<0 else fd; z=.6*z+.4*(zinf(q[0],y,z0,f)+dz)
    return q
P={'carenage int G, pointe av':(2790,2722,-.02),'carenage int G, joint':(2952,2712,-.07),'carenage int G, bout ar':(3118,2720,-.05),
 'carenage milieu G, pointe av':(2532,2268,0),'carenage milieu G, axe au joint':(2660,2266,-.05),'carenage milieu G, bout ar':(2820,2265,-.04),
 'carenage ext G, pointe av':(2220,1756,0),'carenage ext G, axe au joint':(2356,1752,-.04),'carenage ext G, bout ar':(2486,1755,-.03),
 'aileron G coin av int':(2270,1747,0),'aileron G coin av ext':(2134,1509,0),'aileron G BF int':(2454,1712,0),'tab G coin av int':(2414,1712,0),'tab G coin av ext':(2271,1487,0),'aileron G BF ext':(2297,1482,0),
 'saumon G joint BA':(1862,1528,0),'saumon G bout BF':(2281,1414,0),
 'lampe : coin int BA':(1872,1575,0),'joint emplanture BA':(2437,2738,0),'joint emplanture milieu':(2600,2745,0),'joint emplanture pres volet':(2800,2733,0)}
if __name__=='__main__':
    for k,(u,v,dz) in P.items():
        q=surf((u,v),dz); y=abs(q[1]); print('%-32s bras %.3f |y| %.3f z %.3f  c %.3f'%(k,q[0],y,q[2],(q[0]-A.LE(y))/A.c(y)))
