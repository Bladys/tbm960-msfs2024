# Cale une camera sans roulis (point principal au centre) sur la planche A, d'apres des points du bas du chariot. Rend centre, dir, large, focale pour voir.py
import sys, json, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu")
import cotes_gpu as G
from scipy.optimize import least_squares
av=lambda x,y:(110+x/3,640+y/3); ju=lambda x,y:(560+x/4,620+y/4); ro=lambda x,y:(880+x/6,560+y/6)
L=G.LONGERON["lat"]
# (nom, (s,h,lat), pixel, poids)
P=[("jupe bas av",(407,301,L),ju(297,662),1),("jupe chanfrein haut",(295,432,L),ju(172,440),1),("jupe biseau bas av",(292,570,L),ju(178,238),1),
   ("jupe bas ar",(1330,301,L),ju(1390,545),.6),("biseau bas ar",(1399,570,L),ju(1515,112),.6),
   ("jante ar centre",(1703,302,540),ro(1070,1105),1),("jante ar haut",(1703,302+178,540),ro(1090,690),.7),("jante ar bas",(1703,302-178,540),ro(1060,1520),.7),
   ("pare-chocs milieu bas g",(-34,402,300),av(935,382),.6),("pare-chocs milieu bas d",(-34,402,-300),av(180,340),.6),
   ("catadioptre av haut",(344,541,L),ju(207,290),.8),("catadioptre ar bas",(452,472,L),ju(341,380),.8),
   ("bas porte caisse av",(52,681,372),(447,640),.5),("lampe ambre av haut",(876,661,372),ju(700,40),.7),("lampe ambre ar bas",(1008,610,372),ju(885,108),.7),
   ("contact pneu ar",(1703,0,466),ro(880,1765),.4)]
X=np.array([[lat,h,-s] for _,(s,h,lat),_,_ in P],float)/25.4      # H en pouces, hauteurs du bas telles quelles
X[:,1]=[float(G.Y(h)) for _,(s,h,lat),_,_ in P]
U=np.array([p for *_,p,_ in P]); W=np.array([w for *_,w in P])
def cam(q):
    az,el,d,f,cx,cy,ca=q; z=np.array([np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)]); x=np.cross([0,1,0],z); x/=np.linalg.norm(x); y=np.cross(z,x); return z,x,y,np.array([cx,cy,ca])+z*d,f
def proj(q,X):
    z,x,y,C,f=cam(q); D=X-C; dz=-(D@z); return np.stack([768+f*(D@x)/dz,512-f*(D@y)/dz],1)
def res(q): return ((proj(q,X)-U)*W[:,None]).ravel()
best=None
for az in (.4,.55,.7):
  for d in (140,220,320):
    r=least_squares(res,[az,.12,d,2200,0,28,-30],x_scale=[.1,.1,50,500,10,10,10],loss="soft_l1",f_scale=3)
    if best is None or r.cost<best.cost: best=r
q=best.x; print("az %.1f el %.1f dist %.0f f %.0f px"%(np.degrees(q[0]),np.degrees(q[1]),q[2],q[3]),"cout",round(best.cost,1))
E=proj(q,X)-U
for (n,*_),e in zip(P,E): print("%-28s %6.1f %6.1f"%(n,*e))
z,x,y,C,f=cam(q); foc=f/1536*36; Dist=q[2]; ce=C-z*Dist; large=Dist*36/foc
print("centre=%.3f,%.3f,%.3f dir=%.4f,%.4f,%.4f large=%.3f focale=%.3f ratio=%.5f taille=1536"%(*ce,*z,large,foc,1024/1536))
json.dump(dict(q=list(map(float,q))),open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/chassis/camera_A.json","w"))
# lecture inverse : droite pixel -> plan connu
def rayon(px): 
    v=np.array([(px[0]-768)/f,-(px[1]-512)/f,-1]); return C, v[0]*x+v[1]*y+v[2]*z
def sur(px,axe,val):
    o,v=rayon(px); t=(val-o[axe])/v[axe]; p=o+t*v; return "s %.0f h %.0f lat %.0f"%(-p[2]*25.4,p[1]*25.4,p[0]*25.4)
print("--- pare-chocs avant : pli face/coin haut (sur a=+34mm)",sur(av(1052,158),2,34/25.4),"| bas du pli",sur(av(1060,310),2,34/25.4))
print("pli face/coin droit", sur(av(115,125),2,34/25.4),"| bas", sur(av(115,262),2,34/25.4))
print("pli coin/cote (sur lat 590)",sur(av(1290,143),0,590/25.4),"| bas",sur(av(1287,305),0,590/25.4))
print("joint pare-chocs/jupe haut (lat 590)",sur(av(1474,125),0,590/25.4),"bas",sur(av(1477,275),0,590/25.4))
print("feu g : bord av (sur coin?)",sur(av(1092,222),0,590/25.4),"bord ar lat590",sur(av(1347,215),0,590/25.4))
print("milieu bas g",sur(av(935,382),2,34/25.4)," milieu bas d",sur(av(180,340),2,34/25.4))
print("joint du haut milieu",sur(av(600,137),2,34/25.4))
print("charnieres : ",sur(av(270,105),2,34/25.4),sur(av(332,175),2,34/25.4),"|",sur(av(722,118),2,34/25.4),sur(av(795,195),2,34/25.4))
print("boulons bas :",sur(av(257,310),2,34/25.4),sur(av(826,330),2,34/25.4))
print("garde-boue bout av (lat 590)",sur(ro(460,1040),0,590/25.4),sur(ro(600,1000),0,590/25.4),"bout ar",sur(ro(1545,905),0,590/25.4),"haut",sur(ro(1090,205),0,560/25.4))
print("boucles :",sur(ju(600,650),0,565/25.4),sur(ju(800,640),0,565/25.4),sur(ju(700,688),0,565/25.4),"|",sur(ju(1262,590),0,565/25.4),sur(ju(1450,650),0,565/25.4))
print("bloc sous pare-chocs droit",sur(av(172,430),2,0),sur(av(225,495),2,0))
