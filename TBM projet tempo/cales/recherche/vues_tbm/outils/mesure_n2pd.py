import json,sys,numpy as np; sys.path.insert(0,sys.path[0])
from pose_n2pd import *
v=np.array(json.load(open(sys.path[0]+"/pose_n2pd.json"))); f=np.exp(v[6])*5120; R=Rot.from_rotvec(v[:3]).as_matrix(); o=v[3:6]
def ray(P): P=np.asarray(P,float).reshape(-1,2); d=np.c_[(P[:,0]-W/2)/f,(P[:,1]-H/2)/f,np.ones(len(P))]@R; return d
def sol(P,z=0): d=ray(P); return o+d*((z-o[2])/d[:,2])[:,None]
def planY(P,y): d=ray(P); return o+d*((y-o[1])/d[:,1])[:,None]
def planX(P,x): d=ray(P); return o+d*((x-o[0])/d[:,0])[:,None]
print("camera",o.round(0),"f",round(f)); 
# bloc arriere gauche : arete arriere au sol
B=sol([(2322,2529.3),(2445,2524.8)]); print("G arriere, pied arriere au sol",B.round(0),"longueur vue",round(np.linalg.norm(B[0]-B[1])))
yb=B[:,1].mean()
E=planY([(2318.5,2515),(2445.5,2515),(2443,2470),(2318.5,2470)],yb+20); print("  extremites (plan Y pied+20)",E.round(0),"longueur",round(E[1,0]-E[0,0]),round(E[2,0]-E[3,0]))
for w in (150,160,170):
    S=planY([(2380,2462)],yb+w/2)[0]; print("  largeur supposee",w,"-> hauteur de l'arete du haut",round(S[2],1))
r=planY([(2445,2495),(2476.5,2495),(2460,2471.5),(2460,2523.3),(2470.5,2495),(2475.5,2495)],yb+80); print("  anneau (plan Y pied+80): largeur",round(r[1,0]-r[0,0]),"hauteur",round(r[2,2]-r[3,2]),"barre",round(r[5,0]-r[4,0]),"bas a",round(r[3,2]),"haut a",round(r[2,2]))
b=planY([(2380,2486.3),(2380,2494.6)],yb+30); print("  bande rouge : hauteurs",b[:,2].round(0),"-> largeur suivant la pente 60 deg (mm)",round((b[0,2]-b[1,2])/ (np.sin(np.radians(60))+np.cos(np.radians(60))*(-(o[2]-70)/(o[1]-yb))*0),1))
# bloc arriere droit
B=sol([(3783,2480.5),(3898,2478.8)]); print("D arriere, pied arriere",B.round(0),"longueur",round(np.linalg.norm(B[0]-B[1]))); yb=B[:,1].mean()
E=planY([(3777.5,2460),(3902.5,2460)],yb+20); print("  extremites",E.round(0),"longueur",round(E[1,0]-E[0,0]))
for w in (150,160,170): S=planY([(3840,2414)],yb+w/2)[0]; print("  largeur",w,"-> hauteur",round(S[2],1))
r=planY([(3748.7,2453),(3776,2453),(3763,2429),(3763,2477.8)],yb+80); print("  anneau largeur",round(r[1,0]-r[0,0]),"hauteur",round(r[2,2]-r[3,2]),"de",round(r[3,2]),"a",round(r[2,2]))
b=planY([(3786,2442),(3891.5,2441),(3840,2438.3),(3840,2445.2)],yb+35); print("  bande jaune longueur",round(b[1,0]-b[0,0]),"hauteur",round(b[2,2]-b[3,2],1),"de",round(b[3,2]),"a",round(b[2,2]))
# bloc avant droit : bout interieur visible, plaque ronde
B=sol([(3735,2461.5),(3722,2456.5)]); print("D avant, coin interieur au sol",B.round(0))
x=B[0,0]; P=planX([(3731,2425.5),(3731,2452),(3726.5,2438),(3734.5,2438),(3728,2404)],x); print("  plaque : hauteur",round(P[0,2]-P[1,2]),"centre a",round((P[0,2]+P[1,2])/2),"mm du sol ; sommet a",round(P[4,2]))
# roue avant : bloc arriere
B=sol([(2905,2399.8),(2996,2397.3)]); print("AV arriere, pied",B.round(0),"longueur",round(np.linalg.norm(B[0]-B[1]))); yb=B[:,1].mean()
E=planY([(2901,2385),(2999,2385)],yb+20); print("  extremites",E.round(0),"longueur",round(E[1,0]-E[0,0]))
for w in (150,160,170): S=planY([(2950,2349)],yb+w/2)[0]; print("  largeur",w,"-> hauteur",round(S[2],1))
r=planY([(2842,2367),(2866,2367),(2853,2346.5),(2853,2387)],yb+600); print("  anneau bloc avant : largeur",round(r[1,0]-r[0,0]),"hauteur",round(r[2,2]-r[3,2]))
