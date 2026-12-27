"""position des pneus principaux et jeu avec les blocs (F-HAHF)"""
import sys,numpy as np; sys.path.insert(0,sys.path[0])
from cam import *
from scipy.optimize import least_squares
R,r=8.8,2.8
t=np.linspace(0,2*np.pi,181); b=np.linspace(0,2*np.pi,24,endpoint=False); A,B=np.meshgrid(t,b)
def tore(x,y,a): e=(R-.9*r)+.9*r*np.cos(B); return np.c_[(x+r*np.sin(B)).ravel(),(y+e*np.sin(A)).ravel(),(a+e*np.cos(A)).ravel()]
# sol : bas du pneu droit et bas des blocs
for ph,P in dict(fhahf554=[(1666,1487.5)],fhahf651=[(1682,1508.6)]).items(): print(ph,"bas pneu droit",coupe(ph,P,[1,0,0],-74.3).round(2))
def f(v): 
    y,a=v; return [proj("fhahf554",tore(76.26,y,a))[:,0].min()-1716.2, proj("fhahf651",tore(76.26,y,a))[:,0].min()-1893.6]
# bord avant du pneu gauche (hors blocs) aux deux photos, hauteur du moyeu fixee
for y in (-45.5,-46.5,-47.5):
    s=least_squares(lambda a:f((y,a[0])),[-160]); print("moyeu G : y",y,"a",s.x.round(2),"residus px",np.round(f((y,s.x[0])),2))
def fd(v): x,y,a=v; T=[proj(p,tore(x,y,a)) for p in ("fhahf554","fhahf651")]; return [T[0][:,0].min()-1605.3,T[0][:,0].max()-1723.3,T[1][:,0].min()-1622.1,T[1][:,0].max()-1735.7]
s=least_squares(lambda v:fd((-76.26,-44,v[0])),[-160]); print("moyeu D par le contour : a",s.x.round(2),"residus",np.round(fd((-76.26,-44,s.x[0])),2))
