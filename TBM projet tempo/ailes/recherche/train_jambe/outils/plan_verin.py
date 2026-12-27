# verin dans le plan transversal a=cst (pouces) : a partir du rendu Daher ; repere jambe x exterieur, a avant, h haut depuis axe de roue
import numpy as np
np.set_printoptions(suppress=True,precision=2,linewidth=170)
CAM={1700:(54.69,83.48),1850:(53.28,91.27),1950:(52.47,96.39),2050:(51.75,101.53)}
XS=1442.6; Y0=814.7
def base(f):
    al,zw=CAM[f]; al=np.radians(al); X=np.array([np.sin(al),0,np.cos(al)]); A=np.array([np.cos(al),0,-np.sin(al)])
    S=np.array([(XS-960)/f*zw,(540-Y0)/f*zw,zw]); return X,A,S
def ray(u,v,f): return np.array([(u-960)/f,(540-v)/f,1.])
def plan_a(u,v,f,a):
    X,A,S=base(f); r=ray(u,v,f); M=np.c_[r,-X,-np.array([0,1.,0])]; t,x,h=np.linalg.solve(M,S+a*A); return x,h
def plan_x(u,v,f,x):
    X,A,S=base(f); r=ray(u,v,f); M=np.c_[r,-A,-np.array([0,1.,0])]; t,a,h=np.linalg.solve(M,S+x*X); return a,h
def proj(x,a,h,f):
    X,A,S=base(f); P=S+x*X+a*A+np.array([0,h,0]); return 960+f*P[0]/P[2],540-f*P[1]/P[2]
if __name__=='__main__':
    for aa in (-3.74,-4.5):
        print('plan a =',aa)
        for nom,(u,v) in {'oeil arriere (centre)':(987.5,113),'bride arriere':(1100,141.5),'bride milieu':(1145,155),'bride avant':(1189,170.5),'sortie corps avant':(1270,193),'tige au bord du fut':(1400,230.5)}.items():
            print('%-24s'%nom,' | '.join('f%d x=%7.2f h=%6.2f'%((f,)+tuple(plan_a(u,v,f,aa))) for f in CAM))
        for f in CAM:
            # pied de tige : x=0 dans le plan a
            u0,_=proj(0,aa,30,f); e=np.array(plan_a(987.5,113,f,aa)); t=np.array(plan_a(1400,230.5,f,aa)); s=(t-e)/np.linalg.norm(t-e)
            q=e+s*(0-e[0])/s[0]; print('  f%d : axe tige a x=0 -> h=%.2f ; image x=%.0f ; entraxe si pied a x=0 : %.2f ; pente %.1f deg'%(f,q[1],u0,np.linalg.norm(q-e),np.degrees(np.arctan2(s[1],s[0]))))
