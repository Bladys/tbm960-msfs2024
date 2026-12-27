# joint3d.py : dessine le joint avant du capot inferieur en longueur d'arc depuis l'axe du ventre, et en tire les deux tables (|x| -> s sous le ventre, y -> s sur le bas du flanc)
from essai import *
import numpy as np, json
from scipy.interpolate import PchipInterpolator as Pc, CubicSpline as Cs
sj=lambda y:31.54+.03*y
def pt_t(s,t):
    d,L=PC._coupe(s); l=L[-1]-t; return np.array([np.interp(l,L,d[:,i]) for i in (0,1)])
if __name__=="__main__":
    for s in (31.2,33,35): print("s",s,[(t,*np.round(pt_t(s,t),2)) for t in (6,10,12,14,16,18,20,22,24,26,28,30)])
