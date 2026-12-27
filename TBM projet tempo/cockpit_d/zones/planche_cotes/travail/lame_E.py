import sys; sys.dont_write_bytecode=True
import numpy as np, sur
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d, map_coordinates
pr,c0,ph=sur.camera("E"); G=ph.mean(2); P=lambda X,Y,Z: pr(sur.monde("frein",np.array([[X,Y,Z]])))[0]
q=np.array([P(0,0,0),P(1,0,0),P(0,1,0),P(0,0,1)]); print("px photo par mm : X",(q[1]-q[0]).round(2),"Y",(q[2]-q[0]).round(2),"Z",(q[3]-q[0]).round(2)); cam=np.array(sur.monde("frein",np.eye(3))-sur.monde("frein",np.zeros((1,3))))
F=lambda X,Y:np.array([2090+X*2770/2576/3.6,2468+Y*2770/2576/3.6])
# bord arriere du bout bas : le long de lignes image horizontales, passage clair (rampe) -> sombre (lame)
def passage(a,b,signe,s=2.0,n=400):
    t=np.linspace(0,1,n); X=a[0]+(b[0]-a[0])*t; Y=a[1]+(b[1]-a[1])*t; v=gaussian_filter1d(map_coordinates(G,[Y-.5,X-.5],order=1),s*n/np.hypot(*(np.array(b)-a))/2); g=np.gradient(v)*signe; i=int(np.argmax(g)); return np.array([X[i],Y[i]])
def yz(p,x): return least_squares(lambda w:P(x,w[0],w[1])-p,[0,25]).x
print("bord arriere du bout bas (arete gauche, X -1.4)")
for y in (640,655,670,690,705,720): p=passage(F(630,y),F(690,y),-1); print("  affichage y",y,"photo",p.round(1)," (Y,Z)",yz(p,-1.5).round(2))
print("bord avant (silhouette droite, X +1.9)")
for y in (240,300,360,420,480,540,600,640,680,700): p=passage(F(790,y),F(900,y),1); print("  affichage y",y,"photo",p.round(1)," (Y,Z)",yz(p,2.0).round(2))
print("dessous du bout bas")
for x in (670,690,710,730,750,770,790,805): p=passage(F(x,700),F(x,770),1); print("  affichage x",x,"photo",p.round(1)," (Y,Z) X-1.4",yz(p,-1.4).round(2)," X+1.2",yz(p,1.2).round(2))
