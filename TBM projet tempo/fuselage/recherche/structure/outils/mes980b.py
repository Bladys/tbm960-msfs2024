import sys; sys.path.insert(0,sys.argv[1])
from mes980 import *
def P(t,items,y,**k):
    print("==",t,"| plan y =",y)
    for n,p in items:
        q=plan(p,y,**k); print(f"  {n:34s} bras {q[0]:.3f}  Z {q[2]:.3f}")
P("COM2 (toit)",[("pied AV",(1718,871)),("pied AR",(1685,873.5)),("BA bas",(1712,866)),("BF bas",(1687,866)),("BA haut",(1669,792)),("BF haut",(1651,793)),("coin haut AV",(1669.5,788)),("bout du fouet AR",(1606,789))],0.,x0=6.9,z0=1.7)
P("plot ovale",[("AR",(1763,877)),("AV",(1797,869.5)),("haut",(1787,864)),("bas",(1775,880))],0.,x0=6.3,z0=1.6)
P("trafic GA58",[("socle AR droit",(1900,884)),("socle AV droit",(1931,886)),("socle AV gauche",(1954,875.5)),("lame droite haut AR",(1901.5,855.5)),("lame droite haut AV",(1922.5,857)),("lame gauche haut AR",(1918,848.5)),("lame gauche haut AV",(1940.5,849))],0.,x0=5.9,z0=1.6)
for y in (-.08,-.05,.05,.08): P("GPS",[("proche AR",(2051,894)),("proche AV",(2093,887)),("loin AR",(2074,878)),("loin AV",(2115,879))],y,x0=5.2,z0=1.6)
P("KA61 sup",[("pied AR",(2140,887)),("pied AV",(2168,889.5)),("haut AR",(2139.5,860.5)),("haut AV",(2149,860.5))],0.,x0=4.9,z0=1.6)
P("pointe derive",[("pointe",(1613,869.5))],0.,x0=7.2,z0=1.6)
for y in (-.10,-.15,-.20): P("fouet ELT",[("pied centre",(1375,893)),("bout",(1272,784))],y,x0=8.1,z0=1.6)
for y in (0,-.03,-.06): P("vis pied derive dorsale",[(str(i+1),p) for i,p in enumerate([(1536,867),(1500,868),(1430,870),(1293,873),(1271,866.5),(1252,842),(1233,818),(1215,795),(1196,771)])],y,x0=8.,z0=1.6)
P("dard",[("bout haut",(796,877)),("bout milieu",(798,889)),("joint dard/fuselage haut",(966,875)),("BF gouverne pied",(957,864))],0.,x0=11.,z0=1.4)
P("face avant nez",[("pointe cone",(3400,1335))],0.,x0=.5,z0=.6)
print("== avec la peau"); 
L("arriere droit",[("prise statique centre",(1193,1080)),("prise statique haut",(1188,1072)),("prise statique bas",(1197.5,1087)),("triangle rouge haut",(1210,1003)),("triangle rouge pointe",(1211,1016)),("trappe ELT bas AR",(1200,1024)),("trappe ELT bas AV",(1218,1027)),("ouie haut AR",(1306,1165)),("ouie haut AV",(1354,1187)),("ouie bas AV",(1378,1227)),("ouie bas AR",(1329,1201)),("marquage",(1018,986)),("carenage empennage vis b1",(961,958)),("vis b2",(975,958)),("vis b3",(989,957)),("vis h1",(971,895)),("vis h2",(987,897)),("vis h3",(999,909.5)),("vis h4",(1009.5,927))],x0=9.,z0=1.)
for y in (-.18,-.25,-.32): P("quille ventrale droite : emplanture",[("AR haut",(1153,1103)),("AV haut",(1477,1263)),("joint",(1250,1160))],y,x0=8.5,z0=.4)
for y in (-.25,-.32,-.40): P("quille ventrale droite : bout",[("AR bas",(1180,1175)),("AV bas",(1461,1294)),("joint bas",(1242,1202))],y,x0=8.5,z0=.3)
for y in (0,-.1): P("sous le ventre",[("lame KA61 haut AR",(2416,1481)),("lame haut AV",(2434.5,1484)),("lame bas AR",(2420,1504)),("lame bas AV",(2428,1505)),("coffret AR haut",(2509,1484)),("coffret AV haut",(2614,1494)),("coffret AR bas",(2508,1499)),("coffret AV bas",(2607,1508)),("mat haut",(2553,1502)),("mat bas",(2552,1516)),("tube AR",(2476,1506))],y,x0=3.3,z0=0.)
