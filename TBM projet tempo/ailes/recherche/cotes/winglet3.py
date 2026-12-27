"""winglet : plan (vue de dessus) et profil lateral, en combinant photo de face (profil en envergure), photo du dessus G960 p.6 (N960?, camera g06) et photo laterale F-HAHF"""
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np, json
from g06cam import *
import g06cam as G6
from camera import Cam
ext=np.array([(6.417,-.010),(6.408,-.050),(6.398,-.104),(6.388,-.145),(6.378,-.199),(6.368,-.239),(6.358,-.279),(6.347,-.333),(6.340,-.360),(6.331,-.386),(6.321,-.412),(6.308,-.436),(6.295,-.461),(6.279,-.483),(6.262,-.504),(6.242,-.523),(6.220,-.540),(6.197,-.555),(6.171,-.566),(6.145,-.575),(6.118,-.581),(6.105,-.585)])
inn=np.array([(6.385,-.011),(6.375,-.051),(6.363,-.091),(6.353,-.131),(6.346,-.186),(6.336,-.212),(6.323,-.251),(6.313,-.291),(6.303,-.318),(6.287,-.341),(6.274,-.365),(6.257,-.386),(6.236,-.403),(6.210,-.413),(6.183,-.415),(6.155,-.415),(6.100,-.417)])
# ligne moyenne : milieu exterieur/interieur pris le long de la normale (approx par parametre d'abscisse curviligne)
def res_(P,n=60): s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; t=np.linspace(0,s[-1],n); return np.c_[np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])]
moy=(res_(ext)+res_(inn))/2; moy=np.vstack([[6.405,0.0],moy]) if moy[0,1]<0 else moy
def ymoy(h): o=np.argsort(moy[:,1]); return np.interp(h,moy[o,1],moy[o,0])       # h = hauteur sous le sommet (negative)
if __name__=='__main__':
    print('ligne moyenne |y| pour h =',[(h,round(float(ymoy(h)),3)) for h in (0,-.1,-.2,-.3,-.35,-.4,-.45,-.49)])
    x=np.load(G6.__file__.replace('g06cam.py','g06_cam2.npy')); cam=x[:9]; v=x[9:12]
    def ray(uv): F=np.exp(cam[6]); d=np.array([(uv[0]-W/2-cam[7])/F,-(uv[1]-H/2-cam[8])/F,1.0]); return cam[:3],d@rot(cam[3:6])
    for cote,sg,PT in (('droite',1,dict(BA=[(1158,287),(1167,290),(1175,297),(1183,303.5),(1190,310),(1197,315.5),(1205,320),(1213.8,324.3)],BF=[(1218.6,340.8),(1212,344),(1205,347),(1198,350),(1192,352.5)])),('gauche',-1,dict(BA=[(341.5,599),(339.3,610),(340.2,622),(341.8,632),(344,640),(346.5,650),(350.0,660),(353,667)],BF=[(355.4,668.0),(362,667.5),(367.5,666)]))):
        zs=v[0]+6.0805*np.tan(np.radians(6.5))+(v[1] if sg<0 else v[2])+.526+.0; print(cote,'sommet z',round(zs,3))
        for n,L in PT.items():
            for uv in L:
                C,d=ray(uv); best=None
                for h in np.linspace(0,-.5,251):
                    z=zs+h; q=C+(z-C[2])/d[2]*d; e=abs(q[1])-ymoy(h)
                    if best is None or abs(e)<abs(best[0]): best=(e,h,q[0],abs(q[1]))
                print('   %s %s  h %.3f |y| %.3f bras %.3f (ecart %.3f)'%(n,uv,best[1],best[3],best[2],best[0]))
