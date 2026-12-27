import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/mesures")
from cal01d import *
pts={"G bord avant ext":(330,960),"G avant couture ext":(445,940),"G avant couture int":(578,940),"G avant coin int":(655,945),"G coin int bord":(684,965),"G bord int ruban y1000":(687,1000),"G bord int y1050":(684,1050),"G bord int y1100":(677,1100),
"G couture trav g":(396,1031),"G couture trav d":(557,1032),"G couture ext bas":(376,1061),"G couture int bas":(551,1103),
"D avant coin int":(870,942),"D bord int y1000":(846,1000),"D bord int y1050":(849,1050),"D bord int y1100":(853,1100),"D avant couture int":(955,937),"D avant couture ext":(1078,932),"D couture trav g":(971,1023),"D couture trav d":(1133,1023),"D couture int bas":(979,1103),"D couture ext bas":(1161,1068)}
for ys in (-1.5,0.0,1.5,3.0):
    print("--- plan y =",ys)
    for k,u in pts.items():
        q=plan(c,[u],(0,ys,0),(0,1,0))[0]; print("  %-24s x %6.2f a %8.2f"%(k,q[0],q[2]))
