# la bande blanche de gauche est-elle un montant (plan a = -75) ou une cornière longitudinale ? rangee de cinq trous
import sys, numpy as np
from scipy.optimize import least_squares
sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/soute/outils","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"]
import rayons as r
H=1.5*np.array([(375,296),(382,343),(391,376),(398,402),(403,421)],float)
px=lambda P: np.array([np.ravel(r.px(np.array(q,float))) for q in P])
def f(w): x,y,a0,d=w; return (px([(x,y,a0+d*k) for k in range(5)])-H).ravel()
for g in ((7,-24,-85,1.65),(7.4,-20,-75,1.6),(6.3,-23,-80,3)):
    s=least_squares(f,g); print("longitudinal", s.x.round(2), "residu px", np.round(np.sqrt(np.mean(s.fun**2)),2), s.fun.round(1))
def g_(w): x,y0,dy,dx=w; return (px([(x+dx*k,y0+dy*k,-75.) for k in range(5)])-H).ravel()
s=least_squares(g_,(7,-19,-1.3,0)); print("dans le plan a -75, pas constant", s.x.round(2), "residu px", np.round(np.sqrt(np.mean(s.fun**2)),2), s.fun.round(1))
def h(w): x,y,a0=w; return (px([(x,y,a0+1.65*k) for k in range(5)])-H).ravel()
s=least_squares(h,(6.5,-25,-88)); print("longitudinal pas 1,65", s.x.round(2), "residu", np.round(np.sqrt(np.mean(s.fun**2)),2), s.fun.round(1))
