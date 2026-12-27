import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
from scipy.optimize import least_squares
def charge(n):
    f,C,R,cx,cy,m=pickle.load(open(f"{sys.argv[1]}/{n}.pkl","rb")); c=Cam(2*cx,2*cy,m); c.f,c.C,c.R=f,C,R; return c
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
def peau(c,p,off=0.,s=1,x0=6.5,z0=.9):
    r=least_squares(lambda q:c.proj((q[0],s*(Y(q[1],q[0])-off),q[1]))-np.array(p,float),[x0,z0]); return r.x,np.abs(r.fun).max()
def plan(c,p,x,y0=.6,z0=1.):
    r=least_squares(lambda q:c.proj((x,q[0],q[1]))-np.array(p,float),[y0,z0]); return r.x
T=charge("7tc"); U=charge("7tg"); A=charge("ain")
hy,hz=.35,1.565
def ferme(p,th):
    a=-np.radians(th); dy,dz=p[0]-hy,p[1]-hz; return np.array([hy+dy*np.cos(a)-dz*np.sin(a),hz+dy*np.sin(a)+dz*np.cos(a)])
print("== 7TC montant AR porte cabine (plan bras 7.15)")
for n,p in (("fixation verin",(794,299)),("petit",(803,362)),("penne/loquet",(803,385)),("gros trou",(805,402)),("trou",(805,416))): print(n,np.round(plan(T,p,7.15),3))
print("== 7TC bord AV de la porte levee (plan bras 6.10), ramene a la fermeture")
for n,p in (("chape verin",(717,151)),("axe blanc",(736,137)),("penne/trou",(779,109)),("verin bas visible",(673,264))):
    q=plan(T,p,6.10,1.,2.); print(n,"ouvert",np.round(q,3),[ (th,np.round(ferme(q,th),3)) for th in (100,104,108)])
print("== 7TG verin AR (plan bras 7.12)")
for n,p in (("bas",(1088,282)),("haut visible",(1078,216)),("bas bis",(1087,275))):
    q=plan(U,p,7.12,.6,1.5); print(n,np.round(q,3),[(th,np.round(ferme(q,th),3)) for th in (100,104,108)])
print("== crochets de la levre basse, porte levee (7TG) : intersection avec la porte a theta")
def porte(c,p,th,off=.05):
    # point (bras, z ferme) sur la surface interieure de la porte ouverte de th
    def g(q):
        x,z=q; y=Y(z,x)-off; a=np.radians(th); dy,dz=y-hy,z-hz
        return c.proj((x,hy+dy*np.cos(a)-dz*np.sin(a),hz+dy*np.sin(a)+dz*np.cos(a)))-np.array(p,float)
    r=least_squares(g,[6.6,.6]); return r.x,np.abs(r.fun).max()
for n,p in (("crochet AV",(945.5,107)),("crochet milieu",(1018,104)),("crochet AR",(1083,101)),("plaque signaletique",(985,108)),("hublot coin haut-AV ferme",(946,170)),("hublot bas-AR ferme",(995,215)),("trappe mecanisme coin",(940,140)),("trappe mecanisme coin 2",(1015,124)),("fenetre rect AR",(1075,152)),("fenetre rect milieu",(1018,165)),("fenetre rect AV",(922,170)),("bord levre AV",(900,121)),("bord levre AR",(1113,97))):
    for th in (104,): 
        r,e=porte(U,p,th); print(f"{n:28s} theta {th}: bras {r[0]:.3f} Z ferme {r[1]:.3f} (err {e:.2f})")
print("== 7TC memes crochets")
for n,p in (("crochet AV",(906,101)),("crochet milieu",(941,130)),("crochet AR",(964,155))):
    r,e=porte(T,p,103); print(n,np.round(r,3),round(e,2))
print("== porte pilote, montant AR de l'ouverture (7TC, peau)")
for n,p in (("ferrure",(466,354)),("trou+blanc",(460,389)),("trou noir",(452,402)),("ferrure basse",(441,445)),("charnon haut arriere",(452,270))):
    r,e=peau(T,p,.03,1,4.75,1.); print(n,np.round(r,3),round(e,2))
print("== seuil (7TG), sur la surface de peau decalee de 3 cm")
for n,p in (("gache AV",(926,460)),("montant escalier AV",(933,456)),("montant escalier AR",(1002,453)),("gache milieu",(1015,455)),("gache AR",(1067,448)),("coin bas AV ouverture",(903,452)),("coin bas AR ouverture",(1090,440))):
    r,e=peau(U,p,.03,1,6.6,.35); print(n,np.round(r,3),round(e,2))
print("== cotes droit vus a travers la porte (7TG) : interieur cote droit y=-(Y-0.05)")
for n,p in (("cadre plein haut",(993,270)),("cadre plein milieu",(993,330)),("cadre plein bas",(1000,440)),("nervure sous hublot 3",(945,400)),("nervure sous hublot 4",(1042,400)),("lisse 1 (sous hublots)",(960,360)),("lisse 2",(960,392)),("lisse 3",(960,426)),("lisse 1b",(1080,350)),("cadre AR",(1066,330)),("cadre AR2",(1085,400)),("cloison trous",(1085,425))):
    r,e=peau(U,p,.05,-1,6.6,.8); print(n,np.round(r,3),round(e,2))
