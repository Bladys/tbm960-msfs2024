# trous des reperes de verrou et fente du coin, vus sur les deux photos -> l le long de vitre_porte : mesure le decalage entre les deux cameras
src=open("refonte/retours_copie8/porte/mesure_pli.py",encoding="utf-8").read(); exec(src[:src.index("S=[(")])
for nom,A,B in (("trou haut montant",("p14",300/1.5+300,335/1.5+300),("fh",230+(1480-906)/2,160+710/2)),("trou bas montant",("p14",510/1.5+300,1025/1.5+300),("fh",230+(1520-906)/2,160+1455/2))):
    for cam,x,y in (A,B):
        k=coupe(cam,(x,y),fS,5,130,2500); q=K.vers_carte(k[-1:])[0]; l,d=c.proche(q); print(nom,cam,"y %.2f a %.2f l %.0f d %.0f bord %.0f"%(k[-1][1],k[-1][2],l[0],d[0],-R_.proche(q)[1][0]))
k=coupe("fh",(230+(1010-906)/2,160+355/2),fS,5,130,2500); q=K.vers_carte(k[-1:])[0]; print("trou haut arriere fh y %.2f a %.2f bord %.0f"%(k[-1][1],k[-1][2],-R_.proche(q)[1][0]))
