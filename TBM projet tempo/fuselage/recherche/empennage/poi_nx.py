import numpy as np, importlib.util, io, contextlib
s=importlib.util.spec_from_file_location("b","ba_nx.py"); b=importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
C=b.cam[:3]
def hw(arm): return np.interp(arm,[6.0,6.875,7.52,8.04,8.56,8.86,9.33,9.92,10.01],[.677,.662,.58,.51,.44,.40,.31,.222,.190])
def yp(uv,y): return b.aty(uv,-abs(y))
def fus(uv,k=.95):
    a=8.5
    for _ in range(40): q=yp(uv,k*hw(a)); a=.5*a+.5*q[0]
    return q
def finy(z,arm):  # half thickness of the fin skin, crude from the front view
    return np.interp(z,[2.45,2.6,2.9,3.1,3.5,3.85,4.12,4.35],[.10,.095,.084,.084,.071,.052,.046,.044])
def fin(uv,k=1.0):
    y=.07
    for _ in range(30): q=yp(uv,y); y=k*finy(q[2],q[0])
    return q
def stab(uv,dz=0.0,yt=None):   # plane z = 2.20 + .1139|y| + dz
    P,d=b.ray(uv); # z + .1139*y = 2.20+dz with y negative on the left
    n=np.array([0,.1139,1.0]); t=(2.20+dz-P@n)/(d@n); return P+t*d
def p(n,q): print("  %-34s arm %.3f y %.3f z %.3f"%(n,*q))
print("VOR blade (L)")
p("root nose",yp((2712,1158),.055)); 
for n,uv in (("outer front corner",(2818,1128)),("outer rear corner",(3008,1168))):
    for y in (.18,.20,.21,.22): p(n+" y=%.2f"%y,yp(uv,y))
p("root rear",yp((2926,1202),.055)); p("foot front",yp((2768,1184),.06)); p("foot rear",yp((2885,1212),.06)); p("foot screw 1",yp((2798,1181),.06)); p("foot screw 2",yp((2854,1191),.06))
print("fin / rudder")
for n,uv,k in (("fixed tip front rounding",(3022,684),0.0),("fixed tip top rear",(3113,682),.3),("fixed tip gap bottom",(3035,820),.6),("horn front top",(3130,692),.3),("horn LE bottom",(3055,821),.4),
  ("horn/rudder notch corner",(3298,888),.8),("oblique joint TE end",(3403,1040),.05),
  ("screw1",(3297,907),.8),("screw2",(3319,932),.7),("screw3",(3340,957),.6),("screw4",(3362,982),.45),("screw5",(3380,1004),.3),
  ("wick root",(3485,796),0.0),("wick tip",(3566,820),0.0),
  ("slot top",(2841,1568),1.0),("slot bottom front",(2832,1583),1.0),("slot rear",(2861,1593),1.0),
  ("rudder screw A",(2860,1612),1.0),("rudder screw B",(2834,1656),1.0),("rudder screw C",(2806,1700),1.0),
  ("tab top hinge",(3117,1571),.4),("tab top TE",(3212,1587),.02),("tab bottom hinge",(2905,2094),.5),("rudder bottom TE",(3035,2109),.02),
  ("rudder lower front corner",(2553,2012),1.0),("rudder oblique end",(2606,2050),1.0),("fin rear foot corner",(2617,2072),1.0),
  ("grommet",(2548,1995),1.0),("rivet",(2518,1956),1.0),("rivet",(2503,1979),1.0),("rivet",(2489,1995),1.0),
  ("fillet screw 1",(1964,1657),.8),("fillet screw 2",(2022,1709),1.),("fillet screw 3",(1964,1764),1.),("fillet screw 4",(1905,1822),1.),("fillet screw 5",(1844,1881),1.),("fillet screw 6",(1781,1943),1.),
  ("fin rivet a",(1847,1917),1.),("fin rivet b",(1827,1936),1.),("fin rivet c",(1807,1955),1.),
  ("boot screw low rear",(2033,1699),1.),("boot screw low front",(1974,1647),.8),("boot screw",(2111,1621),1.),("boot screw",(2187,1547),1.),("boot screw top rear",(2938,817),1.),("boot screw",(2874,879),1.),
  ("boot air fitting",(2063,1538),.7)):
    q=yp(uv,0.0) if k==0.0 else fin(uv,k); p(n,q)
print("fillet lower edge screws (y .10-.02)")
for uv,y in (((604,1827),.03),((772,1846),.05),((1095,1883),.075),((1404,1918),.09),((1693,1953),.10)): p("screw %s"%(uv,),yp(uv,y))
print("fuselage side")
for n,uv,k in (("static centre",(2060,2508),.95),("static left",(2042,2508),.95),("static right",(2078,2508),.95),("static top",(2060,2488),.95),("static bottom",(2060,2528),.95),("hole1",(2060,2500.5),.95),("hole2",(2061,2513.5),.95),
  ("fwd disc centre",(473,2660),.95),("fwd disc L",(460,2660),.95),("fwd disc R",(490,2660),.95),("fwd text ring top",(475,2638),.95),("fwd text ring bottom",(472,2688),.95),
  ("plate TL",(2791,2323),.9),("plate TR",(2847,2328),.9),("plate BL",(2788,2374),.9),("plate BR",(2844,2379),.9),("N text L",(2792,2386),.9),("N text R",(2837,2399),.9),
  ("tail cone joint bottom",(3010,2440),.6),("joint screw",(3024,2417),.75),("joint top",(3031,2310),.95),("yellow mark",(2988,2401),.75)):
    p(n,fus(uv,k))
print("stab root fairing screws")
for uv,y in (((2800,2193),.2),((2842,2156),.17),((2893,2140),.15),((2851,2262),.215),((2909,2291),.20),((2970,2306),.18),((3024,2313),.17),((3036,2331),.165)): p("s %s"%(uv,),yp(uv,y))
print("stabiliser")
p("LE root at fairing",stab((2838,2185),0.02)); p("boot rear root",stab((2900,2251),-.03))
scr=[(2900,2245),(2940,2232),(2980,2220),(3022,2207),(3064,2195),(3108,2182),(3153,2168),(3199,2154),(3300,2126),(3348,2111),(3402,2095),(3456,2079),(3514,2062),(3574,2044),(3635,2025),(3698,2006),(3766,1987),(3833,1966),(3905,1945),(3979,1923),(4138,1876),(4222,1851),(4308,1827),(4397,1800)]
for uv in scr: p("boot screw %s"%(uv,),stab(uv,-.04))
for n,uv,dz in (("LE outer end of boot",(4381,1730),0.0),("fixed tip outer/aft",(4492,1740),-.01),("horn LE bottom",(4492,1700),0.0),("horn tip top",(4510,1628),.05),
  ("elevator TE tip",(5080,1890),0.0),("wick tip",(5180,1925),0.0),("hood front",(3850,2170),-.06),("hood rear in",(3970,2195),-.09),("hood rear out",(4000,2178),-.06),
  ("hinge fairing front",(4280,1845),-.05),("hinge fairing rear",(4655,1920),-.07),("elev round panel L",(4760,1890),-.04),("elev round panel R",(4920,1880),-.04),
  ("elevator inner TE",(3445,2300),-.05)):
    p(n,stab(uv,dz))
print("ventral joint top/bottom",yp((2039.5,2783),.17),yp((2092.4,2932),.21))
print("ventral screws rear piece")
for uv in ((2076,2756),(2138,2729),(2196,2711),(2253,2693),(2310,2675),(2365,2659)): p("vs",yp(uv,.172))
print("tail end",yp((3482,2316),0.0))
