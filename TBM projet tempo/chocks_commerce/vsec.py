# section of the Vulcascot chock from the photo of the yellow slice : homography solved with the 3-fold + mirror symmetry
import numpy as np, sys
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.optimize import least_squares
O,D=sys.argv[1:3]
im=np.asarray(Image.open(O+'/Vulcascot_tranches_section_couleurs_1080px.png').convert('RGBA'),float); rgb=im[:,:,:3]; al=im[:,:,3]
r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
box=np.zeros(r.shape,bool); box[170:500,110:400]=True
print('sample front',rgb[320,200],rgb[420,300],'side',rgb[300,318],rgb[360,345],'left edge',rgb[330,150])
m=box&(al>128)&(g>222)&(r>235)&(b<200)
lab,n=nd.label(m); sz=nd.sum(m,lab,range(1,n+1)); m=lab==1+int(np.argmax(sz)); m=nd.binary_closing(m,iterations=2)
hole=nd.binary_fill_holes(m)&~m; hl,hn=nd.label(hole); hs=nd.sum(hole,hl,range(1,hn+1)); k=1+int(np.argmax(hs)); hy,hx=np.where(hl==k); print('hole px',hs.max(),'centre',hx.mean().round(1),hy.mean().round(1),'size',np.ptp(hx)+1,np.ptp(hy)+1)
M=nd.binary_fill_holes(m); print('area px',M.sum()); Image.fromarray((M*255).astype('uint8')).crop((110,170,400,500)).resize((870,990)).save(D+'/vmask.png')
# sub pixel contour by marching along rays from the centre
f=nd.gaussian_filter(M.astype(float),0.7); yy,xx=np.where(M); c0=np.array([xx.mean(),yy.mean()])
ang=np.linspace(0,2*np.pi,1440,endpoint=False); P=[]
for a in ang:
    t=np.arange(20,260,0.25); q=c0+t[:,None]*[np.cos(a),np.sin(a)]; v=nd.map_coordinates(f,[q[:,1],q[:,0]],order=1,mode='constant'); i=np.where(v>0.5)[0][-1]; P.append(c0+t[i]*np.array([np.cos(a),np.sin(a)]))
P=np.array(P); np.save(D+'/vcontour.npy',P)
# initial whitening
X=np.c_[xx,yy]-c0; C=X.T@X/len(X); w,V=np.linalg.eigh(C); W=V@np.diag(w**-0.5)@V.T*50
def app(h,P):
    A=np.array([[h[0],h[1]],[h[2],h[3]]]); q=(P-c0); den=1+q@np.array([h[4],h[5]]); return (q@A.T)/den[:,None]-h[6:8]
def rad(h,N=720):
    q=app(h,P); th=np.unwrap(np.arctan2(q[:,1],q[:,0])); rr=np.hypot(*q.T); 
    if th[-1]<th[0]: th,rr=th[::-1],rr[::-1]
    o=np.argsort(th); g=np.linspace(0,2*np.pi,N,endpoint=False); return np.interp(g,th[o],rr[o],period=2*np.pi)
def cost(h,smooth,full=False):
    R=rad(h); N=len(R)
    if smooth: R=np.real(np.fft.ifft(np.fft.fft(R)*(np.abs(np.fft.fftfreq(N,1/N))<=smooth)))
    phi=h[8]; g=np.linspace(0,2*np.pi,N,endpoint=False)
    f=lambda th: np.interp(th,g,R,period=2*np.pi)
    copies=[]
    for k in range(3):
        copies+= [f(phi+g+k*2*np.pi/3), f(phi-g+k*2*np.pi/3)]
    S=np.array(copies); mean=S.mean(0)
    if full: return S,mean
    s=(S-mean).ravel()/mean.mean()
    return np.concatenate([s*100,[(mean.mean()-60)*1.0,h[4]*2000*0.2,h[5]*2000*0.2,h[6]*0.0,(h[1]-h[2])*5]])
best=None
for p0 in np.radians([90,95,85]):
    h=np.r_[W[0],W[1],0,0,0,0,p0]
    for sm in (6,12,30,0):
        s=least_squares(cost,h,args=(sm,),x_scale=[.1,.1,.1,.1,1e-4,1e-4,1,1,.05],max_nfev=400); h=s.x
    if best is None or s.cost<best.cost: best=s
h=best.x; S,mean=cost(h,0,True); sc=S.std(0).mean()/mean.mean(); print('cost',best.cost.round(2),'relative spread of the 6 copies',(sc*100).round(2),'%  h',h.round(5))
# build the mean section, corner up ; scale : width 170
g=np.linspace(0,2*np.pi,len(mean),endpoint=False)
q=np.c_[mean*np.sin(g),mean*np.cos(g)]    # g measured from the symmetry axis (either corner or flat)
if mean[0]<mean.mean(): q=np.c_[mean*np.sin(g+np.pi/3),mean*np.cos(g+np.pi/3)]
W0=np.ptp(q[:,0]); H0=np.ptp(q[:,1]); print('W/H of the mean section',(W0/H0).round(3)); K=170/W0; q*=K; print('height for width 170 :',(H0*K).round(1)); np.save(D+'/vmean.npy',q)
hc=app(h,np.array([[hx.mean(),hy.mean()]]))[0]*K; hp=app(h,np.c_[hx,hy])*K; A=np.array([[h[0],h[1]],[h[2],h[3]]]); print('hole centre offset from the section centre',hc.round(1)); 
area=0.5*abs(np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1])); print('area cm2 (without hole deduction)',(area/100).round(1))
# hole diameter from area ratio
Mf=np.where(M); den=1+(np.c_[hx,hy]-c0)@h[4:6]; J=abs(np.linalg.det(A))/den**3; print('hole diameter mm',(2*np.sqrt(J.sum()/np.pi)*K).round(1))
Kk=5; I=Image.new('RGB',(1000,900),'white'); dr=ImageDraw.Draw(I); T=lambda p:(500+p[0]*Kk,520-p[1]*Kk)
cols=[(255,0,0),(0,160,0),(0,0,255),(200,120,0),(160,0,160),(0,150,150)]
for i in range(6):
    qq=np.c_[S[i]*np.sin(g),S[i]*np.cos(g)]*K
    if mean[0]<mean.mean(): qq=np.c_[S[i]*np.sin(g+np.pi/3),S[i]*np.cos(g+np.pi/3)]*K
    dr.line([T(p) for p in qq]+[T(qq[0])],fill=cols[i])
dr.line([T(p) for p in q]+[T(q[0])],fill=(0,0,0),width=3); I.save(D+'/vmean.png')
