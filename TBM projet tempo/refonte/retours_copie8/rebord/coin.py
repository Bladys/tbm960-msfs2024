exec(open("refonte/retours_copie8/rebord/croise.py",encoding="utf-8").read().split('res={}')[0])
import pieces6_prise as PR; c=PR.contour(); co=K.C("vitre_porte"); m,l,x,n=PR._ordinaire(1); print("L commun",co.longueur_mm,"L6",c.longueur_mm,"stations",n); g=np.argsort(x); 
for i in g[::1]:
    if 1080<x[i]<co.longueur_mm+1 or x[i]<70: p=m.V.reshape(12,n+1,3)[0,i]; e=m.V.reshape(12,n+1,3)[-1,i]; print("i %3d l6 %6.1f x %6.1f  arete a %.2f y %.2f x %.2f | verre a %.2f y %.2f x %.2f"%(i,l[i],x[i],p[2],p[1],p[0],e[2],e[1],e[0]))
