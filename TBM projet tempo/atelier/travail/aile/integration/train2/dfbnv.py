from fermees import *
import cotes_aile as G
from scipy.interpolate import LinearNDInterpolator
B=np.array(G.de_ferme("porte_basse")); J=np.array(G.de_ferme("porte_jambe")); Bi,Ji=np.linalg.inv(B),np.linalg.inv(J)
def surf(M,xs,as_):
    g=np.array([(x,a) for x in xs for a in as_]); P=G.applique(M,np.array([G.peau(x,a,"b",0) for x,a in g]).reshape(-1,3)); return LinearNDInterpolator(P[:,[1,2]],P[:,0]), P
SB,PB=surf(B,np.linspace(30,55,12),np.linspace(-172,-141,12)); SJ,PJ=surf(J,np.linspace(47,84,12),np.linspace(-172,-141,12))
def dt(uv,S,Mi,cote):
    o,w=C.rayon("dt2",uv,cote); d0=np.linalg.norm(np.array([82,-40,-160])-o); t=np.linspace(d0-40,d0+40,8001); X=o+t[:,None]*w; v=X[:,0]-S(X[:,[1,2]]); ok=np.isfinite(v); i=np.nonzero(ok[:-1]&ok[1:]&(np.sign(v[:-1])!=np.sign(v[1:])))[0]
    if not len(i): return np.full(3,np.nan),np.full(3,np.nan)
    X=X[i[0]]; return X,(Mi@np.r_[X,1])[:3]
P=lambda u,v:(2050+u/5,1380+v/5)
BD=dict(coin_av=(808,1562),bas1=(700,1558),bas2=(500,1545),bas3=(300,1531),coin_ar=(140,1520),ar0=(105,1500),ar1=(88,1430),ar2=(82,1350),ar3=(90,1270),ar4=(112,1180),ar5=(148,1105),ar6=(190,1068),creux=(232,1030),col=(245,990),col2=(262,930),levre_ar=(275,882),levre=(320,884),av1=(850,1510),av2=(878,1440),av3=(895,1360),av4=(900,1300),av5=(897,1240),vis1a=(392,1295),vis1b=(425,1295),vis2a=(615,1312),vis2b=(648,1315),vis3a=(377,1409),vis3b=(409,1409),vis4a=(598,1420),vis4b=(630,1422))
JD=dict(coin_ar=(302,1178),bas=(600,1207),coin_av=(914,1236),av1=(916,1000),av2=(915,800),av3=(913,620),infl=(930,540),obl1=(1000,490),obl2=(1130,405),obl3=(1215,340),ext1=(1252,290),ext2=(1262,220),coin1=(1240,158),coin2=(1190,125),haut1=(1150,115),haut2=(900,97),haut3=(620,70),arr1=(560,72),arr2=(510,100),arr3=(472,155),ar1=(440,300),ar2=(405,500),cran=(392,565),cran2=(375,583),ar3=(350,760),ar4=(325,960))
if __name__=="__main__":
    print("D-FBNV droite, porte basse : repos et ferme (x,a)")
    for n,uv in BD.items(): X,F=dt(P(*uv),SB,Bi,-1); print("  %-8s"%n,X.round(2),"ferme",F[[0,2]].round(2),"r %.2f"%np.hypot(F[0]-40.7,F[2]+156.2))
    print("D-FBNV droite, porte de jambe")
    for n,uv in JD.items(): X,F=dt(P(*uv),SJ,Ji,-1); print("  %-8s"%n,X.round(2),"ferme",F[[0,2]].round(2))
    print("VIS_PORTE_BASSE actuel",G.VIS_PORTE_BASSE)
    from mes_b import dist
