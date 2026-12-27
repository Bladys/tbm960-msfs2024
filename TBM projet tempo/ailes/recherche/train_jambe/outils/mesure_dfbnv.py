# TBM 940 D-FBNV, jambe gauche, train sorti : camera faible perspective issue de la jante ; coordonnees jambe (x ext, a avant, h haut depuis centre roue), pouces
import numpy as np
np.set_printoptions(suppress=True,precision=2,linewidth=190)
def cam(alpha=16.2,k=40.48/4.88,tilt=7.25,mind=(.31,.95),rim=(2260.11,2028.65),xr=-2.8):
    a=np.radians(alpha); m=np.array(mind)/np.hypot(*mind); n=np.array([np.sin(a)*m[0],np.sin(a)*m[1],np.cos(a)])
    d=np.array([np.sin(np.radians(tilt)),-np.cos(np.radians(tilt))]); sz=-(n[0]*d[0]+n[1]*d[1])/n[2]; mu=1/np.sqrt(1+sz*sz); s=np.array([mu*d[0],mu*d[1],mu*sz])
    A=np.cross(n,s); A=A if A[0]>0 else -A
    O=np.array(rim)-k*xr*n[:2]
    return k,n,A,s,O
def pt(c,uv,x): k,n,A,s,O=c; r=(np.array(uv,float)-O)/k-x*n[:2]; a,h=np.linalg.solve(np.c_[A[:2],s[:2]],r); return a,h
def pj(c,P): k,n,A,s,O=c; P=np.atleast_2d(P); return O+k*(P[:,:1]*n[:2]+P[:,1:2]*A[:2]+P[:,2:3]*s[:2])
P=[('bout axe roue interieur',(2260,2028),-3.6),('charniere basse, bout int',(2293,1941),-2.6),('charniere haute, bout int',(2307,1859),-2.6),('sommet compas, bout int',(2312.5,1905),-1.2),('vis du bloc',(2314.5,1847),-.75),
   ('collier haut (bord proche)',(2273.5,1929),-2.1),('collier bas (bord proche)',(2269.5,1953),-2.1),('fut bas (bord proche)',(2281.5,1867.3),-2.2),('fut, bord arriere bas',(2262,1868),0.),('fut, bord arriere haut',(2268,1810),0.),
   ('bras: bord inf pres du fut',(2310,1838),-.85),('bras: rencontre la peau (bord inf)',(2400,1797),-.85),('bras: bord sup pres du fut',(2303,1833),-.85),('bras: bord sup pres peau',(2390,1796),-.85),
   ('fenetre bas ouverture',(2303,1826),-.66),('tige verin: extremite visible',(2258,1801.5),1.),('tige verin: haut visible',(2253,1783),-3.),('oeil de tige (centre sombre)',(2260,1807),1.7),('oeil de tige bord inf',(2261,1814.5),1.7),('pneu bord bas bossage brut avant bloc',(2329,1849),0.)]
if __name__=='__main__':
    C=[cam(al) for al in (14.5,16.2,18.)]
    print('k %.3f'%C[1][0],'n',C[1][1],'A',C[1][2],'s',C[1][3],'O',C[1][4])
    for n,uv,x in P: print('%-40s x%5.1f '%(n,x),' | '.join('a%6.2f h%6.2f'%pt(c,uv,x) for c in C))
    c=C[1]; print('pneu : centre du contour',pj(c,[0,0,0]),'mesure (2262.45,2035.01)')
