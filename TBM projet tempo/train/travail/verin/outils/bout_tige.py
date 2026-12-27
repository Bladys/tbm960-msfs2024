import sys, json, math
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/outils")
from cale_hl import *
from scipy.optimize import brentq
J=json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/cale_hl.json")); cam=np.array(J["cam"]); p=J["p"]; o=(p["ox"],p["oy"],p["oz"]); th=p["th"]
def g(z,r,k="g",o_=o): return EX[k](proj(cam,rond(z,r,o_)))
def zde(px,r,k="g",o_=o,a=5,b=12): return brentq(lambda z:g(z,r,k,o_)-px,a,b)
print("tige visible : rayon d'apres la silhouette, verin 2")
# rayon de la tige : ligne haute passe par (1980,662) environ et basse (1960,745) ; on cherche r qui donne l'ecart
def ligne(r,x):                                                                                             # ordonnees haute et basse de la silhouette du cylindre a l'abscisse x
    Z=np.linspace(6.8,10.8,400); H=[]; 
    for z in Z: u=proj(cam,rond(z,r,o)); H.append((u[:,0],u[:,1]))
    U=np.concatenate([h[0] for h in H]); V=np.concatenate([h[1] for h in H]); m=abs(U-x)<1.2; return V[m].min(),V[m].max()
for r in (.20,.21,.22,.23,.24): print(r,[tuple(np.round(ligne(r,x),1)) for x in (1700,1900)])
for r in (.18,.20,.22): print("bout du chrome (gauche 1983) r",r,"z",round(zde(1983.5,r),3),"soit L2-z",round(p["L2"]-zde(1983.5,r),3))
def flanc(x,y):                                                                                              # point du flanc proche de l'oeil 2 (Y local tourne = tf/2)
    c,s=math.cos(th),math.sin(th)
    def f(v): X=np.array([[v[0]*c-(p["tf"]/2)*s,v[0]*s+(p["tf"]/2)*c,v[1]]])+np.array(o); return (proj(cam,X)[0]-np.array([x,y]))
    s_=least_squares(f,[0,10.5]); return s_.x
for q in ((2037,714),(2034,770),(2058,786),(2088,701),(2068,802),(2085,826)): v=flanc(*q); print("flanc",q,"x %.3f  z depuis le centre de l'oeil %.3f"%(v[0],v[1]-p["L2"]))
print("ecrou : sommets"); 
for q in ((2013,693),(2030,702),(2014,745),(1994,738.5),(2026,774),(2008,767),(2058,688),(2040,681.5),(2034,757)):
    # sommets du six pans : distance a l'axe = R ; on donne z et angle pour R = .29
    for R in (.27,.30):
        f=lambda v:(proj(cam,np.array([[R*math.cos(v[0]),R*math.sin(v[0]),v[1]]])+np.array(o))[0]-np.array(q)); best=min((least_squares(f,[a,10.5]) for a in np.arange(0,6.3,.7)),key=lambda s:s.cost+(0 if (Rot.from_rotvec(cam[1:4]).as_matrix()@np.array([math.cos(s.x[0]),math.sin(s.x[0]),0]))[2]<.2 else 1e3)); print("  ",q,"R",R,"angle %.0f z-L2 %.3f err %.2f"%(math.degrees(best.x[0])%360,best.x[1]-p["L2"],math.sqrt(best.cost)),end=" |")
    print()
# tube intermediaire : silhouette de l'autre verin (1)
def ligne1(r,x):
    Z=np.linspace(2.2,4.6,400); U=[];Vv=[]
    for z in Z: u=proj(cam,rond(z,r)); U.append(u[:,0]); Vv.append(u[:,1])
    U=np.concatenate(U);Vv=np.concatenate(Vv); m=abs(U-x)<1.2; return Vv[m].min(),Vv[m].max()
for r in (.36,.375,.39): print("tube r",r,"a x=950",np.round(ligne1(r,950),1),"(photo : a lire)")
