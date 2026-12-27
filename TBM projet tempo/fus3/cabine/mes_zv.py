import sys, os
B="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_fus/travail_cabine_contre"
os.chdir(B); sys.path.insert(0,B); sys.path.insert(0,B+"/src")
import numpy as np, kt_zv as K, kt_zv2 as Z
np.set_printoptions(precision=2,suppress=True); q=Z.q
def rayon(px,py):
    u=(np.array([px,py])/3.5+[1000,500])/2; f=np.exp(q[6])*1000
    d=K.rmat(q[:3]).T@np.array([(u[0]-500-q[7])/f,(u[1]-319.5-q[8])/f,1.]); o=q[3:6]
    h=lambda A:np.array([-A[1]/.0254,A[2]/.0254+K.Y0,43.25-A[0]/.0254])
    O_=h(o); D=h(o+d)-O_; return O_,D
def plan(px,py,x): o,d=rayon(px,py); t=(x-o[0])/d[0]; return o+t*d
def cab(X): return Z.cab(np.asarray(X,float).reshape(-1,3))
if __name__=="__main__":
    o,d=rayon(700,1200); print("camera",o)
    # im/zv_pied.jpg : recadrage (600,1050)-(1100,1890) agrandi 3 fois, affiche 1190x2000 -> pixel affiche x 1.26/3
    aff=lambda x,y:(600+x*1.26/3,1050+y*1.26/3)
    P={"cuir haut avant":(130,215),"cuir haut milieu":(400,240),"cuir haut arriere":(640,300),"nez":(40,310),"bas nez":(140,440),"plaque haut av":(165,385),"plaque bas av":(265,570),"plaque bas ar":(885,585),"plaque coin ar":(970,440),"plaque sommet":(915,237),"creux":(690,462),"bande noire bas av":(290,640),"coin avant haut":(222,640),"embout avant g":(222,632),"embout avant d":(292,655),"coin bas av":(290,790),"vis":(290,770),"coin bas av 2":(340,790),"pointe ar":(950,662),"embout ar":(975,625),"boulon ar":(985,690),"moquette":(1010,850),"bande noire haut av":(255,578)}
    for n,(x,y) in P.items():
        p=aff(x,y); print("%-22s"%n,"x=18",plan(*p,18.)[1:],"  x=17.5",plan(*p,17.5)[1:],"  x=17",plan(*p,17.)[1:])
