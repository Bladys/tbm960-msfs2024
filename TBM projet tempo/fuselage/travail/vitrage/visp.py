"""vis relevees sur N961PG (cote droit) : positions H, ecart au contour du verre et pas"""
from vpic2 import *
F._MEMO.clear()
def rel(nom,L,v,k,x0,y0,dx,dy,aff):
    kk,C=F.contour(nom); C=T.serre(T.direct(C),.05,.05); W=T._dehors(C); S_=T.longueur(C); R=[]
    for x,y in L:
        try: r=rayon(v,x0+x*aff/k,y0+y*aff/k,dx,dy)
        except IndexError: print("   hors peau",x,y); continue
        q=kk.de_points([r])[0]; d=q-C; i=int((d*d).sum(1).argmin()); R.append((r,float(d[i]@W[i]),S_[i]))
    for a,b in zip(R,R[1:]+[None]): print("   (%.2f %.2f %.2f) e %.2f  pas %s"%(*a[0],a[1],"%.2f"%np.linalg.norm(b[0]-a[0]) if b else "-"))
pane=[(237,163),(296,218),(368,267),(430,320),(498,375),(564,432),(636,487),(705,541),(772,595),(849,649),(921,710)]
glace=[(80,165),(138,215),(197,262),(261,314),(323,366),(389,415),(456,464),(520,523),(588,578),(655,636),(722,690)]
if __name__=="__main__":
    print("rangee du verre de pare-brise (droite)"); rel("pare_brise_d",pane,"zpg_vd",2.6667,600,120,8,0,1.549)
    print("bord du verre vu (e attendu 0 a -.1)"); rel("pare_brise_d",[(216,95),(262,150),(330,205),(480,325),(600,415),(735,505),(850,620),(960,690)],"zpg_vd",2.6667,600,120,8,0,1.549)
    print("rangee avant de la glace droite"); rel("vitre_droite",glace,"zpg_vd",2.6667,600,120,8,0,1.549)
    print("rangee interieure arriere"); rel("vitre_droite",[(232,165),(175,267),(160,370),(150,475),(137,784),(130,985)],"zpg_vd",2.6667,120,140,2,1,1.3356)
    print("rangee exterieure arriere"); rel("vitre_droite",[(138,73),(128,162),(107,255),(92,350),(82,450),(68,655),(62,762),(57,865)],"zpg_vd",2.6667,120,140,2,1,1.3356)
