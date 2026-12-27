import numpy as np, sys
from trc import *
from cotes_aile import PEAU, uv, y_haut, y_bas
c = cam("hegm")
E = [(215,1058),(243,1000),(260,900),(300,740),(350,600),(400,460),(450,355),(520,250),(590,150)]; E = [(3300+x/2,1200+y/2) for x,y in E]
AR = [(588,150),(470,165),(330,195),(265,212)]; AR = [(3300+x/2,1200+y/2) for x,y in AR]
CA = [(265,212),(300,160),(350,135),(430,118)]; CA = [(3300+x/2,1200+y/2) for x,y in CA]
R = np.array(c["R"]); pos = np.array(c["pos"])
def ray(p): d = R.T @ np.array([(p[0]-c["cx"])/c["f"], (p[1]-c["cy"])/c["f"], 1.0]); return pos, d/np.linalg.norm(d)
for xe in (182.6, 183.2, 183.8, 184.3):
    print("x =", xe, "a_ba", round(float(G.a_ba(xe)),2))
    for p in E:
        o, d = ray(p); t = (xe - o[0])/d[0]; P = o + t*d
        try: yh = float(np.ravel(y_haut(xe, P[2]))[0]); 
        except Exception as e: yh = float("nan")
        # distance a la section
        v = np.linspace(-9, 6, 3001); S = PEAU.point(np.stack([np.full(len(v), -xe), v], 1)); k = np.argmin(np.hypot(S[:,1]-P[1], S[:,2]-P[2])); n = PEAU.normale(np.array([[-xe, v[k]]]))[0]; dist = (P - S[k]) @ n
        print("   y %.2f a %.2f | v %.2f hauteur au-dessus de la peau %.2f" % (P[1], P[2], v[k], dist))
print("bord arriere, coupe a = a_ba(x) - da")
for da in (3.0, 3.5, 4.0):
    print(" da", da)
    for p in AR:
        o, d = ray(p); x = 182.0
        for _ in range(20): t = (float(G.a_ba(x)) - da - o[2])/d[2]; P = o + t*d; x = P[0]
        v = np.linspace(-12, 0, 3001); S = PEAU.point(np.stack([np.full(len(v), -x), v], 1)); k = np.argmin(np.hypot(S[:,1]-P[1], S[:,2]-P[2])); n = PEAU.normale(np.array([[-x, v[k]]]))[0]
        print("   x %.2f y %.2f a %.2f | hauteur %.2f" % (P[0], P[1], P[2], (P - S[k]) @ n))
