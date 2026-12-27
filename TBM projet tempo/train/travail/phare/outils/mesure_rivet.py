# rivet du bras : base sur le dessous du bras, bout, tete sur le pied (repere C du module)
from repere import *
import compare_sup as CS
i_=math.radians(K.PHARE_INCL); _GK=np.stack([[1,0,0],[0,math.cos(i_),math.sin(i_)],[0,-math.sin(i_),math.cos(i_)]],1); BK=_GK@base(.113,.015,0.0); OK_=np.array(K.PHARE_T)+_GK@np.array([-.030,.084,0.0]); v=CS.MV["support"]
def plan_C(q,axe,val): e=np.zeros(3); e[axe]=val; P=sur_plan(np.atleast_2d(q),OK_+BK@e,BK[:,axe]); return (P-OK_)@BK
def px_C(P): P=np.atleast_2d(np.asarray(P,float)); return px(OK_+P@BK.T)
Y_BRAS,EP=-2.561,.262; y1=Y_BRAS-EP
# agrandissement c_zoom_rivet : 662 px de large pour fx .41-.53, 461 px de haut pour fy .67-.78
f=lambda x,y:(v["x0"]+(.41+.12*x/662)*v["w"],v["y0"]+(.67+.11*y/461)*v["h"])
for n,x,y in (("base, bord droit",450,135),("base, bord gauche",200,135),("base, centre",325,140),("ombre a gauche",105,230)): print("%-22s"%n,"sur le dessous du bras :",np.round(plan_C(f(x,y),1,y1)[0],3))
for n,x,y in (("trou du bout, centre",268,283),("bout, bord gauche",110,300),("bout, bord droit",370,295),("bout, bas",270,343)):
    for z in (-1.30,): print("%-22s"%n,"plan z %.2f :"%z,np.round(plan_C(f(x,y),2,z)[0],3))
# bosse au-dessus du pied : agrandissement c_zoom_support2, 997 x 588 pour fx .32-.99, fy .36-.88
g=lambda x,y:(v["x0"]+(.32+.67*x/997)*v["w"],v["y0"]+(.36+.52*y/588)*v["h"])
for n,x,y in (("bosse, sommet",228,214),("bosse, bord gauche",178,226),("bosse, bord droit",275,222),("dessus du pied, a cote",140,228),("bout du pied",100,240)): print("%-22s"%n,"plan z -1.04 :",np.round(plan_C(g(x,y),2,-1.04)[0],3)," plan z -1.30 :",np.round(plan_C(g(x,y),2,-1.30)[0],3))
# profil vertical du dessus du pied, pour la hauteur de la bosse
for X in (-1.25,-1.20,-1.15,-1.10,-1.05,-1.00,-.95,-.90):
    a,b=px_C([[X,-2.52,-1.04],[X,-2.34,-1.04]]); t=np.linspace(0,1,400)[:,None]; q=a+(b-a)*t; c=np.mean([CS.photo(q,(s,)).mean(1) for s in ("07","7b","3l")],0); from scipy.ndimage import gaussian_filter1d; G=np.gradient(gaussian_filter1d(c,8)); k=int(G[60:].argmin())+60; print("x %.2f : dessus du pied (ou de la bosse) a y %.3f"%(X,plan_C(q[k],2,-1.04)[0][1]))
