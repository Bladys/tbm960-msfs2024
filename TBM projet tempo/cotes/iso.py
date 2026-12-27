import numpy as np
from scipy.optimize import least_squares
K=np.sqrt(1/3); A8=np.sqrt(2/3)
def axes(deg): 
    t=np.deg2rad(deg); u=np.array([np.cos(t),-np.sin(t)]); n=np.array([np.sin(t),np.cos(t)]); return u,n
def cercle(pts,deg=30,cx0=None):
    P=np.array(pts,float); u,n=axes(deg)
    def f(p): d=P-p[:2]; return np.hypot(d@n,(d@u)/K)-p[2]
    c=P.mean(0) if cx0 is None else np.array(cx0,float)
    r=least_squares(f,[c[0],c[1],100]); return r.x, np.abs(r.fun).max()
def ext(cx_from=None): pass
u,n=axes(30)
def droite(p): return float(np.array(p)@n)
print("== Cylindre 107650 (capture 1172x938)")
trous=[(755,133),(810,135),(868,183),(909,257),(916,329),(877,379),(726,177)]
(cx,cy,R),e=cercle(trous); print("cercle de vis bride: centre",(round(cx,1),round(cy,1)),"R",round(R,1),"ecart max",round(e,1))
ech=R/2.87; print("echelle px/in",round(ech,2))
bh=np.mean([droite(p) for p in [(500,282),(597,226)]]); bb=np.mean([droite(p) for p in [(632,520),(733,462)]])
th=np.mean([droite(p) for p in [(670,213),(763,160)]]); tb=np.mean([droite(p) for p in [(780,405),(872,351)]])
fh=np.mean([droite(p) for p in [(427,317),(473,290)]]); fb=np.mean([droite(p) for p in [(573,562),(605,543)]])
print("OD fut",round((bb-bh)/ech,2),"OD tube",round((tb-th)/ech,2),"OD bandeau",round((fb-fh)/ech,2)," axes n:",round((bb+bh)/2,1),round((tb+th)/2,1),round((fb+fh)/2,1), "bride",round(np.array([cx,cy])@n,1))
ax=(bb+bh)/2
def centre_tangent(p_haut,p_bas): return (np.array(p_haut)+np.array(p_bas))/2
def abscisse(p): return float(np.array(p)@u)/A8/ech
rim_a=(fb-fh)/2; cxr=396+0.70711*rim_a; 
print("bride avant (abscisse, pouces)")
xr=np.array([cxr,(ax-n[0]*cxr)/n[1]])
xb=centre_tangent((499,283),(633,520)); xf=centre_tangent((597,226),(733,462)); xt=centre_tangent((670,213),(780,405))
for nom,p in (("bord avant",xr),("fin bandeau",xb),("fin fut",xf),("debut tube",xt),("bride",np.array([cx,cy]))): print("  ",nom,p.round(1),"a=",round(abscisse(p)-abscisse((cx,cy)),2))
# bride exterieure : extremes
droite_x=929; haut_y=117
sol=least_squares(lambda q:[q[0]+0.70711*q[2]-droite_x, q[1]-0.91287*q[2]-haut_y, (np.array(q[:2])@n)-ax],[cx,cy,R]).x; print("bride OD",round(2*sol[2]/ech,2),"centre",sol[:2].round(1))
print("alesage avant: leftmost interieur 406 ->", round(2*(cxr-406)/0.70711/ech,2), " second epaulement 443")
print("== Bague 630 (capture 1172x938)")
(cx,cy,R),e=cercle([(70,356),(157,460),(113,484)],cx0=(107,419)); s=R/2.96; print("centre",round(cx,1),round(cy,1),"R",round(R,1),"echelle",round(s,2))
for nom,x in (("ext gauche",40),("int gauche",51)): print(nom, "R(in)=",round((cx-x)/0.70711/s,2))
print(" ext haut",round((cy-332)/0.91287/s,2)," ext droite",round((174-cx)/0.70711/s,2)," ext bas",round((506-cy)/0.91287/s,2))
print("  douille 540: longueur", round(np.hypot(341-292,203-228)/A8/s,2),"diam",round((np.array((346,206))@n-np.array((338,193))@n)/s,2))
print("== Bague beta 620 (fig 919 px)")
e630=(795-683)/2/0.91287; s=e630/3.81
(cx,cy,R),e=cercle([(688,362),(699,459),(743,461)],cx0=(712,415)); print("centre",round(cx,1),round(cy,1),"R trous",round(R/s,2),"in  echelle",round(s,2))
print(" ext gauche",round((cx-661)/0.70711/s,2)," haut",round((cy-343)/0.91287/s,2)," droite (avec largeur)",round((770-cx)/0.70711/s,2)," bas",round((481-cy)/0.91287/s,2))
