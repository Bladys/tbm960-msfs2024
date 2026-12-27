import io, contextlib, numpy as np, importlib.util
def load(n):
    s=importlib.util.spec_from_file_location(n,n+".py"); b=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
    return b
B=load("ba_tg")
# half width tables of the fuselage: constant section + tail taper from the plan view
def yz(z): return B.yz(z)
def show(n,u,y): q=B.aty(u,-abs(y)); print("  %-34s arm %.3f  z %.3f  (|y| %.2f)"%(n,q[0],q[2],abs(y))); return q
print("predictions: static port L", np.round(B.proj(B.cam,np.array([[9.032,-.349,1.855]])),1), " knob 7.530/1.688", np.round(B.proj(B.cam,np.array([[7.53,-.55,1.688]])),1))
print("end frame"); 
for n,u,y in (("top corner",(1310,494.7),.0),("edge upper",(1311.3,505),.13),("edge mid",(1312.5,522),.165),("edge low",(1312.5,545),.15),("tab",(1317.5,530),.17),("bottom corner",(1313.5,550.5),.0)): show(n,u,y)
print("wing attach covers (red)")
for n,u,y in (("front cover left edge",(599.5,670),.70),("front cover right edge",(616,670),.70),("front centre top",(607.8,650),.70),("front centre bottom",(607.8,697),.70),("rear left edge",(679.5,670),.70),("rear right edge",(692,670),.70),("rear centre top",(685.7,657.5),.70),("rear centre bottom",(685.7,700),.70)): show(n,u,y)
print("yellow flange between them"); show("front",(618,661),.68); show("rear",(679,660),.68)
print("rail"); 
for n,u in (("curved, low end",(541,665)),("",(546,659)),("",(555,652)),("",(565,647.5)),("curved, top end",(580,643.5)),("straight, front end",(595,643)),("rear end",(770,641))): show(n,u,.655)
print("tabs"); 
for u in ((600.5,641),(620.5,640.5),(643,640),(664,639.5),(685,639.3),(727.5,640),(747.5,640),(768,640.5)): show("",u,.664)
print("vertical strip"); show("top",(708.3,637),.665); show("bottom",(708.3,690),.45)
print("holes below the rail"); 
for u in ((630,668),(644.5,668),(660.5,668),(638,673.5),(631,678),(645.5,678),(658,676),(662,676),(665,676),(669.5,676)): show("",u,.60)
print("front of the main spar"); show("plate top",(572.5,660),.62); show("plate bottom",(570.5,683),.5); show("hole front",(574,673),.58); show("hole rear",(585,673),.58); show("hole top",(579,667),.6); show("hole bottom",(579,679),.56); show("small hole",(565,667),.6); show("small hole",(561,667),.6)
print("behind the rear fitting"); show("clip",(697,663),.63); show("dark area front",(694,676),.6); show("dark area rear",(706,676),.6)
print("lower lap line front"); show("",(440,658.5),.62); show("",(520,658.7),.62)
print("cabin door opening"); 
for n,u,y in (("front edge",(779.5,600),.675),("rear edge",(918,560),.67),("top edge",(850,497.7),.50),("sill, inner opening",(850,643.5),.67),("sill, light ledge low edge",(850,656.5),.66),("outer lower edge",(850,661.5),.66),("front lower corner",(786,662),.655)): show(n,u,y)
print("crew door opening"); 
for u in ((510,565),(511.3,590),(515,622),(522,637),(530,640.8),(552,640.6),(568,631),(589,620.5),(596,609),(601,590),(610.5,562),(611.3,520),(604,511.5),(574,512.8)): show("",u,yz(float(B.aty(u,-.65)[2])))
print("ventral fin left"); 
for n,u,y in (("front top",(1031,642),.163),("front bottom",(1047,658.5),.209),("rear bottom",(1165.5,619.5),.209),("rear top",(1155.5,600),.17)): show(n,u,y)
print("tail marks"); 
for n,u,y in (("spot near static port",(1153.5,562.5),.349),("hole",(1284.5,511.5),.18),("hole",(1272.5,511.3),.19),("spot",(1290.5,501.5),.15),("spot",(1293,525),.18),("spot",(1282,521),.19),("dark spot under keel",(1209,582.5),0),("step on the top line",(1104,490.5),0)): show(n,u,y)
print("top line, y 0"); 
for u in ((640,485.2),(715,485.4),(940,486),(1100,489),(1106,491),(1180,494),(1240,494),(1300,494.7)): show("",u,0)
print("keel line, y 0"); 
for u in ((1165,597),(1190,588.5),(1230,576),(1270,564),(1310,551.5)): show("",u,0)
