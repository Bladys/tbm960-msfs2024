import numpy as np, sys, json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
src=open(sys.argv[1]+"/echelle.py").read().split("R0=Rot.from_rotvec")[0]; exec(src)
z=np.load(D+"/fit2.npy"); OFF=2.5; ech=(45.5-OFF)/44.0; f,rv,t=np.exp(z[0]),z[1:4],z[4:7]
def inv(P):
    X=np.array([151.35+0.6*P[0],56.76+0.6*P[1]]); best=None
    for s0,x0 in ((40,0),(30,0),(22,2),(12,1)):
        r=least_squares(lambda q:(proj(pale(np.array([q[0]]),np.array([q[1]]),*z[7:12],OFF,ech),f,rv,t)[0]-X),[s0,x0])
        if best is None or r.cost<best.cost: best=r
    s,x=best.x; a,b=np.interp(s,stA,xA),np.interp(s,stF,xF); return round(s,2),round(x,2),round((a-x)/(a-b),3)   # station, x, fraction de corde depuis BA
G={"argent/noir":[(72.7,148.3),(120,142.5),(165,137.3)],"noir/blanc":[(70.7,156),(120,153),(173.3,151.7)],"blanc/noir":[(70,165),(120,166),(186.7,170.7)],
"bouclier bord int":[(75,120),(71.7,140),(70.3,180),(72.3,200),(78.3,221.7),(100,260),(128.3,300),(156.7,331.7),(179.3,355)],"bouclier fin":[(175,360),(180,357)],
"autocollant bouts":[(188.7,298),(248.7,350)],"autocollant cotes":[(228,313),(208,330)],"degivreur":[(180,360.7),(200,360.5),(213,360.7),(221.7,366.7),(240,387),(273,420),(303,448)]}
for k,v in G.items(): print(k,[inv(P) for P in v])
print("bouclier sur le plan Hartzell (station, x):")
for i in (37,36,41,40,39):
    P=c25[i]; st=(488.8-P[:,1])/8.795; x=(P[:,0]-141.75)/8.795; print("  chaine",i,[(round(a,2),round(b,2)) for a,b in list(zip(st,x))[::max(1,len(st)//6)]])
