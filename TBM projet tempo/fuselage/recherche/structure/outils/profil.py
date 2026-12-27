# Conversion pixels -> metres pour la photo de profil du fuselage nu (4000x2664).
# Modele : axe optique perpendiculaire au plan de symetrie, centre optique = centre de l'image.
import numpy as np
F,D0,CX,CY=4807.0,14.80,2000.0,1332.0      # focale px, distance au plan de symetrie (m)
# demi-largeur exterieure en fonction de la hauteur (vue de face du 700B, I4061000AAAFMA8000, 210,3 px/m)
zs=np.array([0,.03,.095,.19,.38,.60,.81,1.0,1.20,1.33,1.427,1.50,1.56,1.60,1.62])
hw=np.array([0,.25,.455,.55,.62,.65,.661,.65,.62,.59,.535,.46,.36,.22,0])
# facteur de largeur selon le bras (vue de dessus du 700B)
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
ZC=1.40; XC=6.236
def w(z,x): return float(np.interp(z,zs,hw)*np.interp(x,xa,fa)/0.96)
def conv(px,py,mode="g"):
    x,z=6.,1.
    for _ in range(12):
        h={"g":w(z,x),"c":0.,"d":-w(z,x)}[mode] if mode in "gcd" else 0.
        p=D0-h; x=XC+(px-CX)*p/F; z=ZC-(py-CY)*p/F
    return x,z
if __name__=="__main__":
    T=[("firewall / skin front edge",902,1600,"g"),
("baggage opening FWD edge",928,1600,"g"),("baggage opening AFT edge",1053,1600,"g"),("baggage opening top edge",990,1517,"g"),("baggage opening bottom edge",990,1695,"g"),
("longitudinal lap joint under baggage door",1000,1709,"g"),
("tape strip front (vertical)",1172,1620,"g"),("tape strip front (horizontal part)",1110,1498,"g"),
("windshield centre post lower end",1137,1424,"c"),("windshield centre post upper end",1365,1303,"c"),
("windshield left pane lowest corner",1175,1464,"g"),("windshield side post lower end",1240,1462,"g"),("windshield side post upper end",1400,1328,"g"),
("pilot door opening: front upper-lower corner",1246,1464,"g"),("pilot door: slanted edge mid",1330,1395,"g"),("pilot door: top front corner",1412,1330,"g"),("pilot door: top edge",1460,1325,"g"),("pilot door: top aft corner",1505,1335,"g"),("pilot door: aft edge vertical part",1512,1400,"g"),("pilot door: aft edge bend",1510,1472,"g"),("pilot door: aft lower corner",1468,1600,"g"),("pilot door: bottom aft end",1365,1663,"g"),("pilot door: bottom front end",1288,1663,"g"),("pilot door: front lower corner",1262,1625,"g"),
("pilot door hinge pocket upper (centre)",1234,1512,"g"),("pilot door hinge pocket lower (centre)",1247,1614,"g"),
("tape strip mid-front (C6?)",1517,1400,"g"),("tape strip mid-aft (C8?)",1710,1450,"g"),
("wing fitting front (red cover)",1505,1700,"g"),("wing fitting rear (red cover)",1708,1712,"g"),
("wing root fairing angle, front end of straight part",1470,1668,"g"),("wing root fairing angle, aft end",1920,1665,"g"),("curved fairing strip, low end",1345,1722,"g"),("curved fairing strip, high end",1430,1675,"g"),("vertical fairing strip",1765,1700,"g"),
("window 1 left: front edge",1585.5,1385,"g"),("window 1 left: aft edge",1678.5,1385,"g"),("window 2 left: front edge",1787.5,1385,"g"),("window 2 left: aft edge",1887.5,1385,"g"),("window top edge",1632,1330.5,"g"),("window bottom edge",1632,1439.5,"g"),
("cabin door opening FWD edge",1946.5,1500,"g"),("cabin door opening AFT edge",2312.5,1400,"g"),("cabin door hinge line",2130,1276,"g"),("hinge front end",1981,1276,"g"),("hinge aft end",2276,1277,"g"),("skin seam front end",1913,1274,"g"),("skin seam aft end",2330,1278,"g"),("cabin door inner head",2130,1294,"g"),("cabin door sill inner",2050,1690,"g"),("cabin door outer lower lip",2050,1708,"g"),
("front jamb fitting upper",1950,1318,"g"),("front jamb fitting lower",1950,1477,"g"),("aft jamb fitting 1",2311,1449,"g"),("aft jamb fitting 2",2311,1484,"g"),("aft jamb fitting 3",2311,1499,"g"),("aft jamb fitting 4",2311,1521,"g"),("aft jamb fitting 5",2311,1552,"g"),
("right window 1 front edge",1623,1390,"d"),("right window 3 front edge",2001,1390,"d"),("right window 3 aft edge",2090.5,1390,"d"),("right window 4 front edge",2192,1385,"d"),("right window 4 aft edge",2279,1385,"d"),
("right side full frame (post)",2155,1560,"d"),("right side part frame under window 3",2048,1600,"d"),("right side part frame under window 4",2246,1560,"d"),
("tape strip aft (C17?)",2612,1400,"g"),
("top line at cabin",1700,1262,"c"),("belly line",1150,1787,"c"),
("rear lap joint front",2640,1545,"g"),("rear lap joint aft",3335,1398,"g"),
("ventral fin root front",2605,1655,"c"),("ventral fin root aft",2925,1556,"c"),("ventral fin tip front",2655,1712,"c"),("ventral fin tip aft",2948,1607,"c"),
("rear end, top",3325,1287,"c"),("rear end, bottom",3342,1428,"c"),("belly at rear bulkhead",2612,1657,"c"),("top line at 2700",2690,1271,"c"),("belly at 3000",3000,1530,"c"),("hole rear left upper",3258,1328,"g")]
    for n,x,y,m in T:
        X,Z=conv(x,y,m); print(f"{n:52s} arm {X:6.3f}  Z {Z:6.3f}")
