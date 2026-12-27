# photo b : coordonnees jambe (x ext, a avant, h haut depuis centre roue) avec camera issue de la jante, pour plusieurs focales
import numpy as np, sys
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils')
import camera_b as cb
np.set_printoptions(suppress=True,precision=2,linewidth=190)
ZR={2300:-2.72,3500:-2.77,5000:-2.80,8000:-2.84}
def cam(f):
    n,c=[s for s in cb.pose(f) if s[0][2]>0 and s[0][0]>0][0]; O=4.88*c-ZR[f]*n
    # direction jambe : perpendiculaire a n et passe par l'axe de tige image (856.6,430)
    r=np.array([(856.6-750)/f,(500.5-430)/f,1.]); # s = alpha*r - O*beta , s.n=0 -> plan contenant O et r
    m=np.cross(O,r); s=np.cross(m,n); s/=np.linalg.norm(s); s=s if s[1]>0 else -s
    A=np.cross(s,n); A/=np.linalg.norm(A)   # avant ?
    if A[0]<0: A=-A
    return f,n,A,s,O
def pt(c,uv,x=None,a=None,h=None):
    f,n,A,s,O=c; r=np.array([(uv[0]-750)/f,(500.5-uv[1])/f,1.])
    if x is not None: M=np.c_[r,-A,-s]; t,a,h=np.linalg.solve(M,O+x*n); return np.array([x,a,h])
    if a is not None: M=np.c_[r,-n,-s]; t,x,h=np.linalg.solve(M,O+a*A); return np.array([x,a,h])
    M=np.c_[r,-n,-A]; t,x,a=np.linalg.solve(M,O+h*s); return np.array([x,a,h])
def proj(c,P):
    f,n,A,s,O=c; q=O+P[0]*n+P[1]*A+P[2]*s; return np.array([750+f*q[0]/q[2],500.5-f*q[1]/q[2]])
if __name__=='__main__':
    C=[cam(f) for f in ZR]
    for c in C: print('f',c[0],'n',c[1],'A',c[2],'s',c[3],'O',c[4],'elev %.1f'%np.degrees(np.arcsin(-c[3][2])))
    P=[('charniere haute, bout interieur',(845.5,362),-2.6),('charniere basse, bout interieur',(847,503.7),-2.6),('sommet, bout interieur',(922.6,443.2),-1.2),('sommet, bout exterieur',(972,438.3),1.3),
       ('bossage avant (centre)',(927,310),0.),('vis bloc',(885.5,310),-.75),('ame avant, bord',(925,275),0.),('semelle bras bord ext bas',(940,238),.85),('semelle bras bord ext haut',(1050,113),.85),('semelle bras bord int bas',(905,235),-.85),('semelle bras bord int haut',(1020,112),-.85),
       ('fenetre bord cote fut (y=150)',(889,150),-.66),('tige centre au bord',(800,181.5),-2.0)]
    for nom,uv,x in P: print('%-34s'%nom,' | '.join('f%d a%6.2f h%6.2f'%(c[0],*pt(c,uv,x=x)[1:]) for c in C))
    # diametres : chrome 825.2..887.6 a y=430 ; collier ; fut
    for nom,(u0,u1,v) in {'chrome':(825.3,887.6,430),'fut bas':(805.5,None,380),'fut haut':(802.5,None,175)}.items():
        for c in C:
            f,n,A,s,O=c; cc=856.6; w=(u1-u0)/2 if u1 else cc-u0
            z=O[2]+s[2]*pt(c,(856.6,v),x=0)[2]; print(nom,'f',f,'diam %.2f po'%(2*w*z/f),end=' ; ')
        print()
