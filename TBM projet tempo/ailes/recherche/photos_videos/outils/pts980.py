import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from cam980 import *
x=np.load('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/cam980.npy')
def P(n,uv,dz=0):
    q=surface(x,uv,dz); y=abs(q[1]); f=(q[0]-A.LE(y))/A.c(y); e=surface(x,(uv[0]+1,uv[1]),dz)-q; g=surface(x,(uv[0],uv[1]+1),dz)-q
    print('%-34s arm %.3f |Y| %.3f z %.3f frac %.3f   per px: du (%.0f,%.0f) dv (%.0f,%.0f) mm   frame x %+.1f a %.1f'%(n,q[0],y,q[2],f,1000*e[0],1000*e[1],1000*g[0],1000*g[1],-q[1]/.0254,43.25-q[0]/.0254)); return q
R=[2170,2144.4,2117.4,2095.6,2073,2049.6,2025.4,2001.6,1978,1955.4,1931,1907,1882.5,1860.6,1838.4,1816.4,1795,1773,1750,1727.2,1704,1681,1658,1634.4, 1607.4,1581.6,1556.4,1528.6,1501.6,1473.2,1445.2,1417.2,1389,1360.4,1334,1307.4,1281,1254,1226.6,1199.2,1173, 1147.2,1118,1089,1059.2,1031.6,1003.6,976,947.8,916,884.4,853,820.6,788.6,756,724,685.6]
RV=[1435,1443,1451.4,1459,1467,1474.6,1483,1491,1498.4,1506.4,1513.6,1522,1530,1537.6,1544.4,1551.6,1559,1566,1573.6,1581.4,1589,1596.4,1604,1611.6,1620.6,1628.6,1637,1646,1655,1664,1673,1682,1691.6,1701,1709,1718,1726.2,1735,1744,1753,1761.6,1769.6,1779,1788.4,1798,1806.6,1815.6,1825,1834,1844.4,1854.4,1864.4,1875,1885.6,1896,1906.6,1919.4]
Y=np.array([surface(x,uv)[1] for uv in zip(R,RV)]); print('right screws Y',np.round(Y,3)); d=np.diff(Y); print('pitch inner %.4f (sd %.4f) centre %.4f (%.4f) outer %.4f (%.4f) last %.3f'%(d[1:23].mean(),d[1:23].std(),d[24:40].mean(),d[24:40].std(),d[41:55].mean(),d[41:55].std(),d[55]))
print('--- right wing')
P('boot inner end (upper edge)',(2176,1430)); P('joint 1 at boot upper edge',(1621,1614.5)); P('joint 2 at boot upper edge',(1161,1764.5)); P('boot outer end',(671,1920.6))
P('skin joint line R a',(1600,1601)); P('skin joint line R b',(1560,1591.5)); P('skin joint line R c',(1500,1589.5)); P('skin joint line R d',(1440,1594))
P('fence front foot',(1333,1677)); P('fence aft top',(1108,1680),.06)
P('spoiler line outer end',(787,1810)); P('spoiler gap a',(1061.6,1717)); P('spoiler gap b',(1067,1717)); P('spoiler gap c',(1078,1712)); P('spoiler line near fence',(1126,1696))
P('fuel cap R centre',(816.5,1823.5)); P('fuel cap R left end',(790,1829)); P('fuel cap R right end',(843,1818)); P('dark mark R centre',(859.5,1806)); P('dark mark L end',(851,1806)); P('dark mark R end',(867.5,1806))
P('TE notch R (flap/aileron?)',(700,1831)); P('notch inner',(716,1830))
print('--- left wing')
P('boot inner end L',(2806.9,1070)); P('joint 1 L',(2980.5,951)); P('boot end at pod saddle L',(3295.9,736.4)); P('boot restart outboard pod L',(3367.3,685)); P('boot outer end L',(3588,532.1))
for n,uv in (('skin joint L a',(2956.9,941.5)),('skin joint L b',(2918.5,935.1)),('skin joint L c',(2856.9,937.7)),('skin joint L d',(2800,944.5))): P(n,uv)
P('fence front foot L',(3120.3,820.7)); P('fence aft foot L',(2891.9,847.8)); P('fence aft top L',(2886.7,833.1),.06); P('fence fastener L',(2905.7,835.3),.03)
P('spoiler inner end L (at fence)',(2986.7,811)); P('spoiler notch in L',(3024.7,787.9)); P('spoiler notch out L',(3041,780)); P('spoiler outer end L',(3233.4,655.2))
P('aileron front inner corner L',(3260.2,642.3)); P('aileron/flap TE gap L (flap corner)',(3185.2,663.2)); P('aileron TE inner corner (up)',(3164.6,658.2),.03)
P('fuel cap L centre',(3367.3,616.8)); P('cap L left end',(3345,624)); P('cap L right end',(3385,610)); P('cap placard L',(3345,632)); P('text outboard L a',(3384,602)); P('text outboard L b',(3414,587))
P('wick aileron L foot',(3307,569.5)); P('tip joint TE L',(3385,526)); P('tip patch corner L front',(3562.5,524)); P('tip patch corner L aft',(3580,494))
