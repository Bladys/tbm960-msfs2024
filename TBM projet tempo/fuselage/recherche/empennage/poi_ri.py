import numpy as np, importlib.util, io, contextlib
s=importlib.util.spec_from_file_location("b","ba_ri.py"); b=importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
def pl(uv,z0,k,side):   # plane z = z0 + k*|y|
    P,d=b.ray(uv); n=np.array([0,-side*k,1.0]); t=(z0-P@n)/(d@n); return P+t*d
def yp(uv,y): return b.aty(uv,y)
def show(n,q): print("  %-36s arm %.3f |y| %.3f z %.3f"%(n,q[0],abs(q[1]),q[2]))
if __name__=="__main__":
    for dz in (-.03,-.06):
        print("LEFT stabilizer lower surface, dz",dz)
        for n,uv in (("tab inner hinge corner",(5155,2135)),("tab inner TE",(5217,2125)),("tab outer hinge corner",(4990,1833)),("tab outer TE",(5007,1830)),
          ("hood front tip",(5010,1980)),("hood rear a",(5060,1963)),("hood rear b",(5064,1988)),
          ("notch mid (orange spot)",(4953,1988)),("notch mid upper",(4950,1975)),("outer small notch",(4848,1801)),("inner dark",(5058,2190)),
          ("gap at horn",(4803,1720)),("gap at root",(5068,2212)),
          ("round panel mid L",(4962,1947)),("round panel mid R",(5013,1947)),("round panel mid T",(4987,1932)),("round panel mid B",(4995,1962)),
          ("round panel out L",(4798,1692)),("round panel out R",(4852,1688)),("round panel out T",(4825,1675)),("round panel out B",(4820,1705)),
          ("oblique screw 1",(4818,1716)),("oblique screw 2",(4838,1712)),("oblique screw 3",(4858,1706)),("oblique screw 4",(4882,1701)),("oblique screw 5",(4905,1695)),
          ("root screw 1",(5165,2138)),("root screw 2",(5171,2152)),("root screw 3",(5179,2165)),("root screw 4",(5187,2179)),("root screw 5",(5194,2193)),
          ("horn boot front out",(4627,1693)),("horn boot rear out",(4662,1693)),("horn boot rear in",(4677,1730)),
          ("boot rear root",(4802,2199)),("boot rear outer",(4622,1722)),("LE root",(4770,2186)),("elevator TE root corner",(5260,2188))):
            show(n,pl(uv,2.20+dz,.1139,-1))
    for dz in (-.03,-.06):
        print("RIGHT stabilizer lower surface, dz",dz)
        for n,uv in (("tab inner hinge corner",(5227,2255)),("tab inner TE",(5283,2247)),("tab outer hinge corner",(5330,2435)),("tab outer TE",(5357,2430)),
          ("hood rear a",(5278,2348)),("hood rear b",(5284,2372)),("notch mid",(5188,2382)),("outer small notch",(5225,2455)),
          ("gap at horn",(5277,2533)),("wick root",(5405,2525)),
          ("horn boot rear in",(5155,2550)),("horn boot rear out",(5171,2569)),("round panel mid c",(5235,2385))):
            show(n,pl(uv,2.20+dz,.1139,1))
