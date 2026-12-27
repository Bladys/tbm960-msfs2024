"""screws per round panel, ellipse fitted on the dark ring first (removes the small residual distortion), then n-fold amplitude on the ellipse parameter ; light"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from ortho_dessous import *
from scipy.ndimage import spline_filter
from scipy.optimize import least_squares
N=720; t=np.linspace(0,2*np.pi,N,endpoint=False)
def bande(d,w): k=np.ones(w)/w; return np.convolve(np.r_[d[-w:],d,d[:w]],k,'same')[w:-w]
def cherche(T,cu,cv,r0,nom,uni):
    G=gaussian_filter(T,1.2)-gaussian_filter(T,14); S=spline_filter(T,order=3); th=np.linspace(0,2*np.pi,90,endpoint=False); rr=np.arange(r0*.82,r0*1.2,.5); M=np.array([map_coordinates(G,[cv+rr*np.sin(a),cu+rr*np.cos(a)],order=1) for a in th]); k=np.ones(9)/9; M=np.stack([np.convolve(np.r_[M[-9:,j],M[:,j],M[:9,j]],k,'same')[9:-9] for j in range(M.shape[1])],1); ri=rr[M.argmin(1)]; px,py=cu+ri*np.cos(th),cv+ri*np.sin(th)
    def f(p): c,s=np.cos(p[4]),np.sin(p[4]); u=(px-p[0])*c+(py-p[1])*s; v=-(px-p[0])*s+(py-p[1])*c; return (np.hypot(u/p[2],v/p[3])-1)*r0
    q=least_squares(f,[cu,cv,r0*1.02,r0*.98,.3],loss='soft_l1',f_scale=1.).x; best=None
    for dr in np.arange(-3,3.1,.5):
        a,b=q[2]+dr,q[3]+dr; c,s=np.cos(q[4]),np.sin(q[4]); X=q[0]+a*np.cos(t)*c-b*np.sin(t)*s; Y=q[1]+a*np.cos(t)*s+b*np.sin(t)*c; v=map_coordinates(S,[Y,X],order=3,prefilter=False); d=v-bande(v,61); d=d/np.maximum(np.sqrt(bande(d*d,121)),.5); F=np.abs(np.fft.rfft(d))/N*2; j=14+int(np.argmax(F[14:33]))
        if best is None or F[j]>best[0]: best=(F[j],j,F)
    F=best[2]; o=np.argsort(-F[14:33])[:4]+14; print('%-34s ellipse centre %+.1f %+.1f semi-axes %.4f %.4f -> n = %d   (%s)'%(nom,q[0]-cu,q[1]-cv,abs(q[2])*uni,abs(q[3])*uni,best[1],', '.join('%d:%.2f'%(i,F[i]) for i in o)),flush=True)
x=np.load(C+'riat_cam2.npy'); I=Image.open(B+'TBM700A_XO125_RIAT2019_dessous_train_rentre_6720.jpg').convert('L'); W,H=I.size; X0,Y0,X1,Y1=1700,1350,3300,2850; im=np.asarray(I.crop((X0,Y0,X1,Y1))).astype(float); del I
P=dict(a=(5.209,4.966),b=(4.825,4.640),e=(3.807,4.988),h=(3.456,4.619),i=(3.172,5.000),j=(2.885,4.601),k=(2.364,4.591),l=(2.394,5.017),m=(1.908,4.574),n=(1.478,4.565),o=(1.052,4.563))
for k,(cy,ca) in P.items():
    u=np.arange(-120,121)*.001; Y,X=np.meshgrid(cy+u,ca+u); q=proj(x[:7],np.c_[X.ravel(),-Y.ravel(),zinf(X,Y,x[7],x[8]).ravel()],rotR,W,H); T=map_coordinates(im,[q[:,1]-Y0,q[:,0]-X0],order=1).reshape(X.shape); cherche(T,120,120,86 if k in 'abehikl' else 78,'RIAT %s |Y| %.3f arm %.3f'%(k,cy,ca),.001)
J=Image.open('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/equipements/n101nx_700_access_plate_closeup.jpg').convert('L')
for nom,cu,cv in (('BAS N101NX closed panel',208,317),('BAS N101NX open hole',810,310)):
    T=np.asarray(J.crop((cu-150,cv-150,cu+150,cv+150))).astype(float); cherche(T,150,150,106 if 'closed' in nom else 104,nom+' (px)',1.)
