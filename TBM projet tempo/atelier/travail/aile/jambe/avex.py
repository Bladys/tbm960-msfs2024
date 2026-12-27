# camera de la photo AVEX (jambe gauche vue de l'arriere), repere jambe (u, h, d)
import numpy as np, sys
from scipy.optimize import least_squares
np.set_printoptions(precision=2,suppress=True)
HE=-20.6
def rot(w):
    a=np.linalg.norm(w)
    if a<1e-9: return np.eye(3)
    k=w/a; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def base(az,el):
    # direction de l'objet vers la camera : arriere et exterieur ; az depuis -d vers +u
    v=np.array([np.sin(az)*np.cos(el),np.sin(el),-np.cos(az)*np.cos(el)]); r=np.cross([0,1,0],v); r/=np.linalg.norm(r); return r,np.cross(v,r),v
def cam(q):
    az,el,D,roll,f,cu,ch,px,py=q[:9]; r,up,v=base(az,el); c,s=np.cos(roll),np.sin(roll); r,up=c*r+s*up,-s*r+c*up; C=np.array([cu,ch,-2.0])+v*D*50
    def P(X):
        X=np.atleast_2d(np.asarray(X,float))-C; z=-(X@v); return np.stack([px*100+f*1000*(X@r)/z,py*100-f*1000*(X@up)/z],1)
    return P,C,v
def sil(P,C,R,h,signe):
    # point de silhouette d'un cylindre vertical (axe u=d=0) a la hauteur h
    c=np.array([C[0],C[2]]); L=np.linalg.norm(c); a=np.arctan2(c[1],c[0]); b=np.arccos(R/L); q=[(R*np.cos(a+s*b),h,R*np.sin(a+s*b)) for s in (-1,1)]; p=P(q); return p[p[:,0].argmin()] if signe<0 else p[p[:,0].argmax()]
def bas(P,R,h,haut=False):
    t=np.linspace(0,2*np.pi,181); p=P(np.stack([R*np.cos(t),0*t+h,R*np.sin(t)],1)); return p[p[:,1].argmin()] if haut else p[p[:,1].argmax()]
VT=np.array([2.14,8.569,-3.72]); VF=np.array([-26.26,10.567,-3.72]); tv=(VF-VT)/np.linalg.norm(VF-VT)
def sur_y(P,C,R,y,s):
    # x de la silhouette a la ligne y
    hs=np.linspace(-14,14,57); p=np.array([sil(P,C,R,h,s) for h in hs]); i=np.argsort(p[:,1]); return np.interp(y,p[i,1],p[i,0])
def res(q,detail=False):
    P,C,v=cam(q); HE=-20.6+q[9]; e=[]; n=[]
    def a(nom,val,ref,w=1): e.append((np.atleast_1d(val)-np.atleast_1d(ref))*w); n.append((nom,np.atleast_1d(val)-np.atleast_1d(ref)))
    a('bout du boulon',P([(2.14,8.569,-4.79)])[0],(333,425))
    a('tube g',sur_y(P,C,1.35,1070,-1),213); a('tube d',sur_y(P,C,1.35,1070,1),386.5)
    a('base fut g',sur_y(P,C,2.24,930,-1),158,.6); a('base fut d',sur_y(P,C,2.24,930,1),437)
    a('bas du fut devant',bas(P,2.2,.06)[1],1003); a('bas du fut a droite',sil(P,C,2.24,.12,1)[1],970,.5)
    a('collier d',sur_y(P,C,2.17,1230,1),434.5); a('collier bas',bas(P,2.08,HE+10.04)[1],1366); a('collier haut devant',bas(P,2.0,HE+12.84)[1],1170)
    p=P([VT+tv*4,VT+tv*11.67]); a('tige axe a 4',p[0][1]-np.interp(p[0][0],[500,840],[420.5,389]),0); a('nez du verin',p[1],(850,388),.6)
    a('tore haut d',sil(P,C,2.40,10.55,1),(404,292),.6); a('haut du fut d',sur_y(P,C,2.30,470,1),415)
    e.append(np.array([(q[7]-6.09)/1.5,(q[8]-7.14)/1.5])*3)
    if detail: return n
    return np.concatenate([np.ravel(x) for x in e])
if __name__=='__main__':
    best=None
    for az in (0.2,.5):
        for D in (.8,1.5,2.5):
            r=least_squares(res,[az,.1,D,0,3.2*D,0,2,6.09,7.14,5.4],x_scale=[.1,.1,.3,.05,.5,1,1,1,1,1],max_nfev=400)
            if best is None or r.cost<best.cost: best=r
    q=best.x; np.save('avex_cam.npy',q); P,C,v=cam(q); HE=-20.6+q[9]; print('enfoncement %.2f'%q[9]); print('cout',best.cost,'az %.1f el %.1f D %.1f roll %.1f f %.0f px pp (%.0f %.0f)'%(np.degrees(q[0]),np.degrees(q[1]),q[2]*50,np.degrees(q[3]),q[4]*1000,q[7]*100,q[8]*100),'camera',C)
    for nom,d in res(q,True): print('  %-22s'%nom,d)
    # inverse : point image -> cylindre R autour de l'axe
    def inv(px,R):
        f=lambda z:(P([(R*np.cos(z[0]),z[1],R*np.sin(z[0]))])[0]-px); r=least_squares(f,[np.arctan2(C[2],C[0]),(px[1]-1000)/-64.]); return np.degrees(r.x[0])%360,r.x[1],np.abs(r.fun).max()
    print('etiquette (collier R 2.17) az, e'); 
    for p_ in ((290,1194),(377,1184),(362,1236),(292,1252),(331,1217)): a_,h,e_=inv(p_,2.17); print(' ',p_,'az %.1f e %.2f'%(a_,h-HE),'%.1f'%e_)
    for nom,p_,R in (('valve embase',(385,1238),2.25),('valve bout jaune',(438,1259),3.35),('bouchon ovale',(386,1320),2.2),('bouchon haut',(396,1285),2.2),('bouchon bas',(383,1354),2.15)): a_,h,e_=inv(p_,R); print(' ',nom,p_,'R %.2f'%R,'az %.1f e %.2f'%(a_,h-HE),'%.1f'%e_)
    print('ressauts a droite (silhouette)'); 
    for y,R in ((748,1.985),(766,2.14),(842,2.14),(860,2.24)):
        hs=np.linspace(0,8,161); p=np.array([sil(P,C,R,h,1) for h in hs]); i=np.argsort(p[:,1]); print('  y',y,'R',R,'h %.2f'%np.interp(y,p[i,1],hs[i]),'x %.0f'%np.interp(y,p[i,1],p[i,0]))
    print('ressauts devant (x 300)'); 
    for q_,R in (((300,768),2.05),((250,790),2.05),((300,868),2.19),((330,860),2.19),((300,590),2.35),((250,582),2.35),((380,592),2.35),((300,283),2.4)): a_,h,e_=inv(q_,R); print(' ',q_,'az %.1f h %.2f'%(a_,h))
    print('plaque du contacteur : coins et vis (R 2.45)'); 
    for q_ in ((150,713),(190,720),(192,815),(186,833),(166,741),(135,752),(170,806)): print(' ',q_,'az %.1f h %.2f %.1f'%inv(q_,2.45))
