import json, numpy as np
from scipy.spatial.transform import Rotation as R
S0=np.array([[-1.,0,0],[0,-1,0],[0,0,1]])
w=json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/cotes/grand2.json")); c=np.array(w["F"])
def rayon(c,uv):
    uv=np.atleast_2d(np.asarray(uv,float)); X=(uv[:,0]-c[7])/c[6]; Y=(uv[:,1]-c[8])/c[6]; x,y=X.copy(),Y.copy()
    for _ in range(25): r2=x*x+y*y; g=1+c[9]*r2+c[10]*r2*r2; x,y=X/g,Y/g
    M=R.from_rotvec(c[3:6]).as_matrix()@S0; d=np.stack([x,y,np.ones(len(x))],1)@M; return d/np.linalg.norm(d,axis=1)[:,None]
def plan(c,uv,p0,n):
    d=rayon(c,uv); k=((np.asarray(p0,float)-c[:3])@np.asarray(n,float))/(d@np.asarray(n,float)); return c[:3]+d*k[:,None]
print("camF",c.round(2).tolist())
P={"G sommet g":(1560,2712),"G sommet d":(1810,2712),"G y2800 g":(1420,2800),"G y2800 d":(1905,2800),"G y2900 g":(1385,2900),"G y2900 d":(1950,2900),"G y3000 g":(1355,3000),"G y3000 d":(1990,3000),"G y3100 d":(2035,3100),"G y3300 d":(2085,3300),"G y3500 d":(2125,3500),"G y3900 d":(2165,3900),
"D sommet g":(2850,2730),"D sommet d":(3110,2730),"D y2900 g":(2680,2900),"D y2900 d":(3260,2900),"D y3000 g":(2645,3000),"D y3000 d":(3290,3000),"D y3300 g":(2545,3300),"D y3600 g":(2500,3600),"D y3900 g":(2480,3900),
"masque G (rouge)":(1610,2580),"masque D (rouge)":(3010,2560)}
for a in (-148,-151,-154):
    print("== plan a",a)
    q=plan(c,list(P.values()),(0,0,a),(0,0,1))
    for k,p in zip(P,q): print("  %-18s x %6.2f y %6.2f"%(k,p[0],p[1]))
