"""what is seen through the flap slot of the RIAT photo (left wing) : ray through an apparent lower-skin point, continued up to the UPPER skin (spoiler opening) and to the mid height"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from ortho_dessous import *
x=np.load(C+'riat_cam2.npy'); p=x[:7]; z0,fl=x[7],x[8]
def zs(arm,y,k):
    s=A.section(min(y,6.08),6.5,2.0,0.)[k]; o=np.argsort(s[0]); return z0+fl*(y/6.0805)**2+float(np.interp(arm,s[0][o],s[1][o]))
def monte(a,y,frac):
    P=np.array([a,-y,zs(a,y,1)]); d=P-p[:3]; d/=np.linalg.norm(d); t=0.
    for _ in range(60):
        q=P+t*d; zl,zu=zs(q[0],abs(q[1]),1),zs(q[0],abs(q[1]),0); t+=.7*((zl+frac*(zu-zl))-q[2])/d[2]
    return P+t*d
print('apparent (arm,|Y|) on the lower skin -> same ray at mid height / at the upper skin')
for n,a,y in (('inner bright tip',5.40,3.905),('inner bright foot',5.45,3.875),('gap 1 start',5.43,4.115),('gap 1 end',5.43,4.175),('gap 2 start',5.42,4.42),('gap 2 end',5.42,4.468),('bracket 3',5.385,4.825),('outer end of the light line',5.39,4.925)):
    m,u=monte(a,y,.5),monte(a,y,1.); print('  %-28s (%.3f, %.3f) -> mid (%.3f, %.3f)  upper (%.3f, %.3f)'%(n,a,y,m[0],-m[1],u[0],-u[1]))
