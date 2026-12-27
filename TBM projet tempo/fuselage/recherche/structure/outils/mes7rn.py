import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
from scipy.optimize import least_squares
def charge(n):
    f,C,R,cx,cy,m=pickle.load(open(f"{sys.argv[1]}/{n}.pkl","rb")); c=Cam(2*cx,2*cy,m); c.f,c.C,c.R=f,C,R; return c
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
c=charge("7rn")
def peau(p,off=0.,s=1,x0=5.8,z0=.9):
    r=least_squares(lambda q:c.proj((q[0],s*(Y(q[1],q[0])-off),q[1]))-np.array(p,float),[x0,z0]); return r.x,np.abs(r.fun).max()
print("== pieds des agrafes (jonction des deux troncons), peau gauche")
for p in ((660,215),(645,237),(632,262),(624,300),(616,345),(613,390),(613,430),(614,470),(618,500),(619,530),(622,560)):
    r,e=peau(p); print(p,np.round(r,3),round(e,2))
print("== decrochement bas et suite")
for p in ((634,570),(655,590),(658,605),(652,620),(667,640),(685,660),(692,675),(710,690),(740,703)):
    r,e=peau(p,0,1,5.6,.3); print(p,np.round(r,3),round(e,2))
print("== rivets / recouvrement bas gauche")
for n,p in (("rang haut",(700,597)),("rang 2",(720,604)),("bord de tole",(730,610)),("rangs lisse 1 AV",(640,508)),("lisse 1 AR",(760,488)),("lisse 2 AV",(690,545)),("lisse 2 AR",(760,540)),("lisse haute AV",(720,397)),("lisse haute AR",(757,390)),("rang vertical 5.7 haut",(683,460)),("rang vertical 5.7 bas",(690,590)),("rang montant porte AV",(762,330)),("rang montant porte AR",(782,330))):
    r,e=peau(p); print(n,np.round(r,3),round(e,2))
print("== issue de secours, trait ajoure, peau droite")
for n,p in (("coin haut AV",(903,238)),("haut AV",(915,231)),("haut milieu",(960,217)),("haut AR",(1005,206)),("coin haut AR",(1020,213)),("AV haut",(902,252)),("AV milieu",(927,320)),("AV bas",(940,395)),("coin bas AV",(950,415)),("bas AV",(968,421)),("bas milieu",(1003,416)),("bas AR",(1040,411)),("coin bas AR",(1060,398)),("AR bas visible",(1067,386))):
    r,e=peau(p,0,-1); print(n,np.round(r,3),round(e,2))
print("== cadres cote droit")
for n,p in (("cadre AV issue, face AR",(915,330)),("cadre AR issue, bord AV",(1050,300)),("cadre AR issue, bord AR",(1070,300)),("rail bas AV",(930,445)),("rail bas AR",(1070,425)),("nervure sous issue haut",(995,425)),("nervure sous issue milieu",(990,500)),("fenetre 3 haut",(1185,200)),("fenetre 3 bas",(1165,332)),("lisse sous fenetre 3",(1150,358)),("lisse 2",(1140,435)),("lisse 3",(1140,517)),("cadre entre 3 et 4",(1255,250)),("nervure 6.39",(1190,400))):
    r,e=peau(p,.03,-1,6.2,.9); print(n,np.round(r,3),round(e,2))
print("== seuil/porte")
for n,p in (("fin charniere? cornière AV",(860,110)),("bloc jaune AV",(858,115)),("bloc jaune AR",(900,97)),("ferrure haute montant (chape verin)",(842,138)),("trou montant",(796,408)),("joint de tole seuil",(872,612)),("ferrure sol cadre",(888,580))):
    r,e=peau(p,.02,1,6.2,1.2); print(n,np.round(r,3),round(e,2))
