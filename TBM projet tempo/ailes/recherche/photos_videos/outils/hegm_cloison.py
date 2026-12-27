"""outline of the wing fence on the F-HEGM photo -> (arm, height above skin) in the plane Y=3.635, vertical or normal to the wing"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
import hegm as G, hegm3 as G3, hegm4 as G4
from hegm import *
from PIL import Image, ImageFilter
D='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/'
im=np.asarray(Image.open(D+'TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg').convert('L').filter(ImageFilter.GaussianBlur(1.2)),float)
def bord(p,n,h=18):   # strongest step along direction n from p (dark outside -> bright inside)
    t=np.arange(-h,h+.1,.5); xs=p[0]+n[0]*t; ys=p[1]+n[1]*t; i=xs.astype(int); j=ys.astype(int); a=xs-i; b=ys-j
    v=(1-b)*((1-a)*im[j,i]+a*im[j,i+1])+b*((1-a)*im[j+1,i]+a*im[j+1,i+1]); g=np.gradient(v); k=int(g.argmax()); return (p[0]+n[0]*t[k],p[1]+n[1]*t[k]),g[k]
P0=[(767,1555),(774,1535),(785,1512),(800,1487),(820,1460),(845,1432),(870,1411),(900,1392),(930,1376),(960,1366),(1000,1361),(1050,1360),(1100,1361),(1200,1366),(1300,1371),(1400,1379),(1500,1390),(1600,1402),(1700,1419),(1800,1436)]
P0=np.array(P0,float); T=np.gradient(P0,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.c_[-T[:,1],T[:,0]]; N*=np.sign(N[:,1])[:,None]
E=np.array([bord(p,n)[0] for p,n in zip(P0,N)]); print('edge px',np.round(E,1).tolist())
X=np.load(D+'outils/hegm_cam5.npy'); y,tk,r=G4.split(X); G3.regle(*tk)
c,d=ray(y,E)
for nom,tilt in (('vertical plane',0.),('plane normal to the wing (6.5 deg)',np.radians(6.5))):
    print(nom); out=[]
    for Y0 in (3.635,):
        for q in d:
            # plane through (Y0, zs) tilted : Y = Y0 - (z-zs)*tan(tilt) ; iterate
            h=.02; 
            for _ in range(30):
                Yp=Y0-h*np.sin(tilt); t=(Yp-c[1])/q[1]; p=c+t*q; zs=float(z_sur(G.TS,p[0]-A.LE(Y0),Y0)); h=(p[2]-zs)/np.cos(tilt)
            out.append((p[0],h))
    out=np.array(out); print('  arm ',np.round(out[:,0],3).tolist()); print('  h mm',np.round(1000*out[:,1],1).tolist())
c1,d1=ray(y,[[765,1562],[5583,1049],[5594,1009],[5710,1034]]); print('--- fence foot with arm 4.66 -> Y ?')
for ar in (4.60,4.62,4.64,4.66):
    t=(ar-c1[0])/d1[0,0]; p=c1+t*d1[0]; print('  arm %.2f Y %.3f z-zs %.4f'%(ar,p[1],p[2]-float(z_sur(G.TS,ar-A.LE(p[1]),p[1]))))
print('--- small plate front edge at silhouette (5583,1049) and top (5594,1009)')
for ar in (4.75,4.78,4.80,4.82,4.845,4.87,4.90):
    q=[]
    for k in (1,2): t=(ar-c1[0])/d1[k,0]; p=c1+t*d1[k]; q.append((round(p[1],3),round(p[2]-float(z_sur(G.TS,ar-A.LE(p[1]),p[1])),4)))
    print('  arm %.3f  low: Y %.3f above skin %.4f | top: Y %.3f above skin %.4f'%(ar,*q[0],*q[1]))
