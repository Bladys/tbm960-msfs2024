# pli cabine de l'ouverture de la glace, releve sur p14 et F-HAHF (plis.jpg) -> (l le long de vitre_porte, ecart mm, + = dehors)
src=open("refonte/retours_copie8/porte/releve_fh.py",encoding="utf-8").read(); exec(src[:src.index("J=[(")].replace("import sys, numpy as np;","import sys, numpy as np; sys.argv=['x'];"))
c=K.C("vitre_porte"); R_=K.C("porte_pilote"); a=lambda *L:[(300+x/1.5,300+y/1.5) for x,y in L]; b=lambda *L:[(230+(x-906)/2,160+y/2) for x,y in L]
S=[("p14",a((100,175),(150,200),(180,240),(230,400),(280,550),(340,690),(400,830),(440,940),(490,1050),(530,1140))),("fh",b((1075,300),(1130,250),(1200,300),(1300,390),(1390,460),(1430,530),(1445,700),(1450,900),(1470,1100),(1480,1250),(1500,1400),(1530,1560))),("fh",b((1040,400),(985,600),(955,800),(948,1000),(955,1200),(975,1390),(1130,1520),(1300,1700)))]
for cam,L in S:
    for p in L:
        k=coupe(cam,p,fS,5,130,2500)
        if not len(k): print(cam,p,"-"); continue
        q=K.vers_carte(k[-1:])[0]; l,d=c.proche(q); e=R_.proche(q)[1]; print(cam,"y %.1f a %.1f  l %.0f  d %.0f  bord porte %.0f"%(k[-1][1],k[-1][2],l[0],d[0],-e[0]))
print("longueur",c.longueur_mm)
for l in range(0,int(c.longueur_mm),100): q=c.a(np.array([float(l)])); P=K.point(q)[0]; print("%d:(%.1f,%.1f)%.0f"%(l,P[1],P[2],-R_.proche(q)[1][0]),end=" ")
