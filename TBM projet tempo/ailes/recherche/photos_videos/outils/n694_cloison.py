"""left fence of N694PB: foot line and top line are both visible -> real height all along, without any model of the wing skin"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from n694 import *
x=np.load('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/n694_cam.npy')
TOP=np.array([(2726,1980.5),(2730.5,1969),(2735,1958.5),(2742,1949.5),(2750,1944.2),(2760,1940),(2780,1934),(2800,1928.4),(2825,1921.5),(2850,1915),(2875,1909),(2900,1903.6),(2925,1899.5),(2950,1896),(2975,1892.6),(3000,1889.4),(3020,1887),(3043.5,1884.4)])
FOOT=np.array([(2726,1981),(2740,1974.8),(2750,1971),(2775,1960.5),(2800,1951.3),(2825,1943.5),(2850,1936.6),(2875,1930.7),(2900,1925.6),(2925,1921.5),(2950,1917.6),(2975,1914.4),(3000,1911.2),(3025,1909),(3046.5,1907.4)])
HOLE=np.array([(2854,1926),(3020,1897.8)])
def plan(uv,Y0):
    c,d=ray(x[:9],uv); t=(-Y0-c[1])/d[:,1]; return c+t[:,None]*d
for Y0 in (3.612,3.635):
    T,F,Ho=plan(TOP,Y0),plan(FOOT,Y0),plan(HOLE,Y0); zf=lambda a:np.interp(a,F[:,0],F[:,2]); skin=surf(F[:,0],np.full(len(F),Y0),x[9],x[10])
    print('--- plane |Y| =',Y0); print(' foot arm',np.round(F[:,0],3).tolist()); print(' foot z - model skin mm',np.round(1000*(F[:,2]-skin),0).astype(int).tolist())
    print(' top arm ',np.round(T[:,0],3).tolist()); print(' height mm',np.round(1000*(T[:,2]-zf(T[:,0])),1).tolist()); print(' holes arm',np.round(Ho[:,0],3).tolist(),'height mm',np.round(1000*(Ho[:,2]-zf(Ho[:,0])),1).tolist())
# small plate : top rear/front corners and foot (light part 3207-3229) , cap ellipse , stubs
PL=np.array([(3205,1923),(3228,1914.5),(3207,1931),(3229,1921.5)]); c,d=ray(x[:9],PL); print('--- small plate corners')
for Y0 in (5.01,5.03,5.05):
    P=plan(PL,Y0); sk=surf(P[:,0],np.full(4,Y0),x[9],x[10]); print(' Y %.2f arm'%Y0,np.round(P[:,0],3).tolist(),'mm above model skin',np.round(1000*(P[:,2]-sk),0).astype(int).tolist())
def sur_peau(uv):
    c,d=ray(x[:9],uv); o=[]
    for q in d:
        z=1.45
        for _ in range(300): p=c+(z-c[2])/q[2]*q; z=.7*z+.3*float(surf(p[0],abs(p[1]),x[9],x[10]))
        o.append(p)
    return np.array(o)
for n,uv in {'cap left/right end':[(3239,1925.5),(3295,1914)],'cap centre':[(3265,1921)],'fence foot front/rear':[(2726,1981),(3046.5,1907.4)],'spoiler end mark (3340-3356,1895)':[(3340,1896),(3356,1893)],'spoiler inner end':[(2977,1917)],'boot-lens strip screws':[(3375.2,1983.8),(3392.4,1957.6),(3409,1974),(3430,1947.6),(3475.5,1943.4)],'dark plate on skin (2915,1987)':[(2895,1997),(2905,1985),(2924,1986)],'joint 1 top/bottom':[(2427,2031)]}.items():
    p=sur_peau(uv); print(n,'arm',np.round(p[:,0],3).tolist(),'|Y|',np.round(-p[:,1],3).tolist())
