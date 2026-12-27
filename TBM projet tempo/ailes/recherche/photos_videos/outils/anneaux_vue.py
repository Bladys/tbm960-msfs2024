"""unrolled rings (angle to the right, radius down) for counting by eye + BAS close-up enlarged"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from ortho_dessous import *
x=np.load(C+'riat_cam2.npy'); I=Image.open(B+'TBM700A_XO125_RIAT2019_dessous_train_rentre_6720.jpg').convert('L'); W,H=I.size; X0,Y0,X1,Y1=1700,1350,3300,2850; im=np.asarray(I.crop((X0,Y0,X1,Y1))).astype(float); del I
P=dict(a=(5.209,4.966),b=(4.825,4.640),e=(3.807,4.988),h=(3.456,4.619),i=(3.172,5.000),j=(2.885,4.601),k=(2.364,4.591),l=(2.394,5.017),m=(1.908,4.574),n=(1.478,4.565),o=(1.052,4.563))
R=np.arange(.060,.104,.0005); T=np.linspace(0,2*np.pi,1800,endpoint=False); Out=Image.new('RGB',(1800+60,len(P)*(len(R)+18)),(20,20,20)); g=ImageDraw.Draw(Out); y0=0
for k,(cy,ca) in P.items():
    TT,RR=np.meshgrid(T,R); Y=cy+RR*np.cos(TT); X=ca+RR*np.sin(TT); q=proj(x[:7],np.c_[X.ravel(),-Y.ravel(),zinf(X,Y,x[7],x[8]).ravel()],rotR,W,H); v=map_coordinates(im,[q[:,1]-Y0,q[:,0]-X0],order=1).reshape(X.shape); m=gaussian_filter(v,40,mode='wrap'); d=v-m; sd=np.maximum(np.sqrt(gaussian_filter(d*d,60,mode='wrap')),1); z=np.clip(128+60*d/sd,0,255).astype('uint8'); Out.paste(Image.fromarray(z).convert('RGB'),(60,y0+9)); g.text((4,y0+40),k,fill=(255,210,0),font=ImageFont.truetype('arial.ttf',22)); y0+=len(R)+18
Out.save(B+'vues/anneaux_RIAT.png'); print(Out.size)
J=Image.open('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/equipements/n101nx_700_access_plate_closeup.jpg').convert('RGB'); a=J.crop((70,180,345,450)).resize((1100,1080),Image.LANCZOS); b=J.crop((680,175,940,445)).resize((1040,1080),Image.LANCZOS); O=Image.new('RGB',(2150,1080)); O.paste(a,(0,0)); O.paste(b,(1110,0)); O.save(B+'vues/bas_trappes_zoom.jpg',quality=92); print(O.size)
