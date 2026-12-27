import numpy as np
# RIAT19 (TBM 700A n.125), recadrage riat19_g_ext.jpg : (pixels du recadrage) <-> plan (x gauche, a) en pouces
src=np.array([[100,287],[1000,208],[1318,672]],float)
dst=np.array([[239.5,-133.9],[239.5,-178.4],[200.8,-182.0]],float)
A=np.linalg.solve(np.c_[src,np.ones(3)],dst)
def P(p): return np.array([p[0],p[1],1.0])@A
def te(x): # bord de fuite usine : a en fonction de x
    return -178.4+(239.5-x)/(239.5-200.8)*(-182.0+178.4)
pts={
 "jeu inferieur aileron, bout exterieur":(670,262),
 "jeu inferieur aileron, bout interieur":(945,735),
 "ligne de compensateur, bout exterieur":(945,215),
 "ligne de compensateur, milieu":(1085,428),
 "ligne de compensateur, bout interieur":(1225,640),
 "plaque verin coin av ext":(925,640),
 "plaque verin coin ar ext":(1040,630),
 "plaque verin coin ar int":(1078,700),
 "plaque verin coin av int":(960,715),
 "biellettes debut":(1185,650),
 "biellettes fin":(1240,658),
 "meche statique base":(1088,352),
 "meche statique bout":(1208,345),
 "carenage volet ext pointe avant":(840,755),
 "carenage volet ext pointe arriere":(1392,742),
 "coin BF aileron ext":(1000,208),
 "coin BF aileron int":(1318,672),
}
for k,p in pts.items():
    x,a=P(p); print(f"{k:42s} x={x:7.1f} in ({x*0.0254:5.3f} m)  a={a:7.1f}  devant le BF={ (a-te(x))*25.4:6.0f} mm")
print("--- carenage des biellettes, d'apres riat19_bielles.jpg (origine 2360,1675, x13.636)")
def Q(u,v): return ((2360+u/13.636-1800)*2,(1675+v/13.636-1380)*2)
for k,uv in {"vis avant ext":(415,320),"vis avant int":(195,520),"demi carenage avant, pointe":(370,400),"ligne compens. cote ext":(700,320),"ligne compens. cote int":(735,500),
 "demi carenage arriere cote ext":(745,350),"demi carenage arriere cote int":(790,490),"demi carenage arriere pointe":(1090,290)}.items():
    x,a=P(Q(*uv)); print(f"{k:34s} x={x:7.1f} in ({x*0.0254:5.3f} m)  a={a:7.1f}  devant le BF={ (a-te(x))*25.4:6.0f} mm")
print("--- aile droite RIAT19 : bande fixe ; repere affine avec 3 points (saumon BF, saumon BA, queue du carenage de volet ext)")
