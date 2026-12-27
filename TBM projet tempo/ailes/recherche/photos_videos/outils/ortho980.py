"""plan view of the upper skins rectified from the AOPA photo with the solved camera ; 4 mm per px ; rulers = official arm (m) and |Y| (m)"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from cam980 import *
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates, gaussian_filter
B='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/'
x=np.load(B+'outils/cam980.npy'); im=np.asarray(Image.open('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/structure/img/aopa_980_3.jpg').convert('RGB'),float)
def carte(sg,mm=4.,y0=.7,y1=6.2,a0=4.36,a1=5.78,loc=True):
    Y=np.arange(y0,y1,mm/1000)[::sg]; Aa=np.arange(a0,a1,mm/1000); YY,AA=np.meshgrid(Y,Aa)
    z=surf(AA,YY,x[9],x[10] if sg<0 else x[11]); q=proj(x[:9],np.c_[AA.ravel(),sg*YY.ravel(),z.ravel()]); o=np.stack([map_coordinates(im[...,k],[q[:,1],q[:,0]],order=1).reshape(YY.shape) for k in range(3)],-1)
    ok=(AA>=A.LE(YY)+.02)&(AA<=A.TE(YY)+.03)
    if loc:
        g=o.mean(-1); w=ok.astype(float); s=40/mm; m=gaussian_filter(g*w,s)/np.maximum(gaussian_filter(w,s),1e-3); d=(g-m); sd=np.sqrt(gaussian_filter(d*d*w,2*s)/np.maximum(gaussian_filter(w,2*s),1e-3)); g2=np.clip(128+55*d/np.maximum(sd,2.),0,255); l=np.stack([g2]*3,-1); l[~ok]=20; return o,l
    return o,o
def regle(a,y0,a0,mm,t,sg=1,y1=None):
    s=3; I=Image.fromarray(np.clip(a,0,255).astype('uint8')); I=I.resize((I.width*s//2,I.height*s//2),Image.LANCZOS); z=1.5/mm*1000; P=Image.new('RGB',(I.width+60,I.height+40),(0,0,0)); P.paste(I,(50,30)); g=ImageDraw.Draw(P); f=ImageFont.truetype('arial.ttf',13)
    for v in np.arange(np.ceil(y0*10)/10,y0+I.width/z,.1):
        u=50+((v-y0) if sg>0 else (y0+a.shape[1]*mm/1000-v))*z; L=12 if abs(v*2-round(v*2))<1e-6 else 5; g.line((u,30-L,u,30),fill=(255,80,80)); 
        if L==12: g.text((u-10,2),'%.1f'%v,fill=(255,200,80),font=f)
    for v in np.arange(np.ceil(a0*10)/10,a0+I.height/z,.1): u=30+(v-a0)*z; g.line((43,u,50,u),fill=(255,80,80)); g.text((8,u-7),'%.1f'%v,fill=(255,200,80),font=f)
    g.text((60,P.height-12) if 0 else (P.width-420,2),t,fill=(200,200,200),font=f); return P
for sg,n in ((-1,'gauche'),(1,'droite')):
    o,l=carte(sg); regle(o,.7,4.36,4.,'AOPA TBM980DAHER-3, %s'%n,sg).save(B+'vues/ortho980_%s.jpg'%n,quality=92); regle(l,.7,4.36,4.,'local contrast, %s'%n,sg).save(B+'vues/ortho980_%s_c.jpg'%n,quality=92); print(n,o.shape)
