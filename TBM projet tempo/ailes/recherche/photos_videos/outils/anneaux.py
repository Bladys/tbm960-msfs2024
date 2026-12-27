"""screws per round access panel : one small rectified tile per panel (light), then unrolled rings, n-fold amplitude for n = 12..36 ; same on the BAS close-up"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from ortho_dessous import *
from scipy.ndimage import spline_filter
N=720; t=np.linspace(0,2*np.pi,N,endpoint=False); c,s=np.cos(t),np.sin(t)
def bande(d,w): k=np.ones(w)/w; return np.convolve(np.r_[d[-w:],d,d[:w]],k,'same')[w:-w]
def cherche(T,cu,cv,rs,nom,uni,DU=(-6,-3,0,3,6)):
    S=spline_filter(T,order=3); best=None
    for du in DU:
        for dv in DU:
            for r in rs:
                v=map_coordinates(S,[cv+dv+r*s,cu+du+r*c],order=3,prefilter=False); d=v-bande(v,61); d=d/np.maximum(np.sqrt(bande(d*d,121)),.5); F=np.abs(np.fft.rfft(d))/N*2; j=12+int(np.argmax(F[12:37]))
                if best is None or F[j]>best[0]: best=(F[j],j,r,du,dv,F)
    F=best[5]; o=np.argsort(-F[12:37])[:4]+12; print('%s : n = %d, screw-circle radius %.4f, amplitudes %s'%(nom,best[1],best[2]*uni,', '.join('%d:%.2f'%(i,F[i]) for i in o)),flush=True)
x=np.load(C+'riat_cam2.npy'); I=Image.open(B+'TBM700A_XO125_RIAT2019_dessous_train_rentre_6720.jpg').convert('L'); W,H=I.size; X0,Y0,X1,Y1=1700,1350,3300,2850; im=np.asarray(I.crop((X0,Y0,X1,Y1))).astype(float); del I
P=dict(a=(5.209,4.966),b=(4.825,4.640),c=(4.501,4.985),e=(3.807,4.988),h=(3.456,4.619),i=(3.172,5.000),j=(2.885,4.601),k=(2.364,4.591),l=(2.394,5.017),m=(1.908,4.574),n=(1.478,4.565),o=(1.052,4.563))
for k,(cy,ca) in P.items():
    u=np.arange(-120,121)*.001; Y,X=np.meshgrid(cy+u,ca+u); q=proj(x[:7],np.c_[X.ravel(),-Y.ravel(),zinf(X,Y,x[7],x[8]).ravel()],rotR,W,H); T=map_coordinates(im,[q[:,1]-Y0,q[:,0]-X0],order=1).reshape(X.shape); cherche(T,120,120,np.arange(72,96,2),'RIAT %s |Y| %.3f arm %.3f'%(k,cy,ca),.001)
A_='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/equipements/n101nx_700_access_plate_closeup.jpg'; J=Image.open(A_).convert('L'); print('BAS close-up',J.size)
for nom,cu,cv in (('BAS N101NX closed panel',208,317),('BAS N101NX open hole',810,310)):
    T=np.asarray(J.crop((cu-150,cv-150,cu+150,cv+150))).astype(float); cherche(T,150,150,np.arange(96,118,2),nom+' (px)',1.)
