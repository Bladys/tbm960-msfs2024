import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/mesures")
from cal01d import *
# ruban bleu du dossier gauche (axe du ruban), de l'arriere-haut vers l'avant-bas
G=[(0,1072),(50,1032),(100,998),(140,968),(165,955),(200,954),(240,975),(280,1003),(320,1035),(360,1070),(395,1103)]
D=[(1523,1005),(1480,975),(1430,952),(1390,943),(1350,945),(1310,965),(1270,1000),(1230,1045),(1200,1080),(1182,1103)]
# haut du cuir (epaule) et bas de l'appuie-tete
E=[(200,886),(240,888),(275,893),(330,920),(375,950),(420,985)]
for xs in (4.0,4.6,5.2):
    print("== plan x =",xs)
    for n,L in (("ruban G",G),("epaule G",E)): 
        q=plan(c,L,(xs,0,0),(1,0,0)); print("  ",n," ".join("(%.1f;%.1f)"%(p[2],p[1]) for p in q))
    q=plan(c,D,(-xs,0,0),(1,0,0)); print("   ruban D"," ".join("(%.1f;%.1f)"%(p[2],p[1]) for p in q))
# largeur assise si y=-4,-3.5,-5
for ys in (-5,-4,-3):
    print("== assise y",ys)
    for k,u in {"bord int 1000":(687,1000),"bord int 1100":(677,1100),"coin int":(655,945),"cout int av":(578,940),"cout ext av":(445,940),"coin ext":(330,960),"coin ext2":(302,990),"trav g":(396,1031),"trav d":(557,1032),"cout int bas":(551,1103),"D int 1000":(846,1000),"D cout int":(955,937),"D cout ext":(1078,932),"D ext":(1215,960)}.items():
        q=plan(c,[u],(0,ys,0),(0,1,0))[0]; print("   %-14s x %6.2f a %7.2f"%(k,q[0],q[2]))
