import numpy as np, importlib.util, io, contextlib
from scipy.optimize import least_squares
s=importlib.util.spec_from_file_location("b","ba_ri.py"); b=importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
cam=b.cam
def pair(n,l,r,g=(9,.2,1.3)):
    f=lambda q: np.r_[b.proj(cam,[[q[0],-q[1],q[2]]])[0]-l, b.proj(cam,[[q[0],q[1],q[2]]])[0]-r]
    s=least_squares(f,g); print("  %-34s arm %.3f |y| %.3f z %.3f  resid px %s"%(n,*s.x,np.round(f(s.x),1)))
    return s.x
print("ventral fins TBM 700A no.125")
pair("front root",(3973,2632),(4007,2690)); pair("front bottom",(4015,2677),(4059,2748)); pair("rear bottom",(4510,2494),(4548,2567)); pair("rear top",(4562,2412),(4593,2471))
pair("joint bottom",(4398,2534),(4432,2598))
print("stab symmetric pairs")
pair("TE outer corner elevator",(4899,1659),(5404,2536),(10.9,2.4,2.4))
pair("tab inner hinge",(5155,2135),(5227,2255),(11,.3,2.2)); pair("tab inner TE",(5217,2125),(5283,2247),(11.1,.3,2.2)); pair("tab outer hinge",(4990,1833),(5330,2435),(11,1.6,2.3)); pair("tab outer TE",(5007,1830),(5357,2430),(11,1.6,2.3))
pair("mid hinge notch",(4953,1984),(5188,2382),(10.7,1.1,2.3)); pair("hood rear mid",(5062,1976),(5281,2360),(10.9,1.1,2.3))
pair("gap end at horn",(4803,1720),(5277,2533),(10.6,2.2,2.4)); pair("horn boot rear inner",(4677,1730),(5155,2550),(10.3,2.2,2.4)); pair("horn boot rear outer",(4662,1693),(5171,2569),(10.3,2.4,2.4))
pair("oblique screw last",(4905,1695),(5376,2517),(10.9,2.3,2.4))
print("wing: flap / fairing"); 
for n,uv,y in (("wing LE/karman corner",(2437,2738),-.757),("root joint mid",(2600,2742),-.757),("root joint aft",(2805,2730),-.757),("flap root fairing front",(2795,2722),-.80),("flap fairing aft tip",(3134,2708),-.80),("flap TE inner",(3112,2692),-.86)):
    print("  ",n,"arm %.3f y %.3f z %.3f"%tuple(b.aty(uv,y)))
