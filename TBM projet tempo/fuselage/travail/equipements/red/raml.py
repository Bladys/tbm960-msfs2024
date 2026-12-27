import sys; sys.path.insert(0,"."); from mesure import *; from scipy.optimize import least_squares
def peau(ph,u,q0=(0,-92)):
    f=lambda q: cam(ph,S.toit(np.array([q[0]]),np.array([q[1]]))[0])[0]-np.array(u,float); r=least_squares(f,q0); return r.x
def cout(x): return float(S.a_couture(np.array([float(S.theta_x(np.array([x]),np.array([-93.]))[0])]))[0])
print("couture du modele a x = 0,-3,-6,-7,-8,-10 :",[round(cout(x),2) for x in (0,-3,-6,-7,-8,-10)])
D=dict(a960=dict(coins=((2184.5,1787.5),(2211.5,1801.5)),disque=(2084.3,1789.0),joint=[(2060,1768.3),(2070,1771.2),(2080,1774.2),(2090,1777.2),(2100,1780.5),(2110,1784),(2120,1787.8),(2130,1791.5),(2140,1795.3),(2150,1799.2),(2160,1803.3),(2170,1807.2),(2180,1811),(2190,1815.2),(2200,1819.7),(2210,1824),(2220,1829),(2230,1833.5)],vis=[(2238,1832),(2217,1822),(2195,1812),(2172,1802),(2151,1794),(2130,1786.5),(2110,1779),(2091,1772),(2069,1766)]),
 a980=dict(coins=((2536,1059.5),(2518,1069.5)),disque=(2527.6,1106.9),joint=[(2490,1105),(2500,1099.5),(2510,1094),(2520,1088.5),(2530,1083.2),(2540,1079),(2550,1073.5),(2560,1068.5),(2570,1064),(2580,1059.8),(2590,1055.5),(2600,1051.8)],vis=[(2494.5,1097),(2508,1090),(2521.5,1083.5),(2534,1077),(2547,1070.5),(2559,1065),(2571,1060),(2582,1055.5),(2593,1051)]))
for ph,d in D.items():
    m=np.mean(d["coins"],0); c=peau(ph,m); k=[peau(ph,u) for u in d["coins"]]; print(ph,"montant : coins",np.round(k,2).tolist(),"milieu",np.round(c,2))
    q=peau(ph,d["disque"]); J=np.array([peau(ph,u) for u in d["joint"]]); V=np.array([peau(ph,u) for u in d["vis"]]); print("   disque",np.round(q,2)," joint",np.round(J,2).tolist()); print("   vis",np.round(V,2).tolist())
    aj=np.interp(q[0],J[np.argsort(J[:,0]),0],J[np.argsort(J[:,0]),1]); print("   disque - joint au meme x : %.2f ; x compte depuis le milieu du montant : %.2f"%(q[1]-aj,q[0]-c[0]), " joint-couture(x corrige) au milieu %.2f, au disque %.2f"%(np.interp(c[0],J[np.argsort(J[:,0]),0],J[np.argsort(J[:,0]),1])-cout(0),aj-cout(q[0]-c[0])))
