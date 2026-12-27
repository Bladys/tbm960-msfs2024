"""plan views of the LOWER skins rectified from two photos taken from below, with the cameras solved by the 'cotes' topic (read only)
 RIAT 2019 TBM 700A no 125 (gear up, flaps about 10 deg) : both wings ; D-FBNV TBM 940 2025-09-24 (flaps TO, gear down) : right wing
 drawn as really SEEN FROM BELOW, nose up : left wing goes to the right of the picture, right wing to the left (nothing mirrored)
 rulers : official arm (m) and |Y| (m) yellow, project x and a (in) blue"""
import sys; sys.dont_write_bytecode=True
C='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/'; B='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/'
sys.path.insert(0,C)
import numpy as np, aile_off as A
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates, gaussian_filter
_Y=np.linspace(.3,6.1,30); _F=np.linspace(0,1,101)
_Z=np.array([(lambda s:np.interp(A.LE(min(y,6.08))+_F*A.c(min(y,6.08)),s[0][np.argsort(s[0])],s[1][np.argsort(s[0])]))(A.section(min(y,6.08),6.5,2.0,0.)[1]) for y in _Y])
def zinf(arm,y,z0,fl):
    f=np.clip((arm-A.LE(y))/A.c(y),0,1)*100; i=np.clip((y-_Y[0])/(_Y[1]-_Y[0]),0,len(_Y)-1.001); i0=i.astype(int); f=np.minimum(f,99.999); j0=f.astype(int); u,v=i-i0,f-j0
    return z0+fl*(y/6.0805)**2+(1-u)*((1-v)*_Z[i0,j0]+v*_Z[i0,j0+1])+u*((1-v)*_Z[i0+1,j0]+v*_Z[i0+1,j0+1])
def rotR(a):
    yaw,pit,rol=a; f=np.array([-np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=np.cos(rol),np.sin(rol); return np.array([c*r+s*u,-s*r+c*u,f])
def rotF(q):
    yaw,pit,rol=q; f=np.array([-np.cos(pit)*np.sin(yaw),-np.cos(pit)*np.cos(yaw),np.sin(pit)]); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=np.cos(rol),np.sin(rol); return np.array([c*r+s*u,-s*r+c*u,f])
def proj(p,X,rot,W,H): d=(np.atleast_2d(X)-p[:3])@rot(p[3:6]).T; F=np.exp(p[6]); return np.c_[W/2+F*d[:,0]/d[:,2],H/2-F*d[:,1]/d[:,2]]
f13=ImageFont.truetype('arial.ttf',13)
def cadre(o,ys,ar,mm,titre):
    m=34; O=Image.fromarray(np.clip(o,0,255).astype('uint8')); F=Image.new('RGB',(O.width+2*m,O.height+2*m+16),(25,25,25)); F.paste(O,(m,m)); g=ImageDraw.Draw(F); sg=1 if ys[1]>ys[0] else -1; px=lambda y:m+(y-ys[0])*sg*1000/mm; py=lambda a:m+(a-ar[0])*1000/mm; lo,hi=min(ys[0],ys[-1]),max(ys[0],ys[-1])
    for y in np.arange(np.ceil(lo*10)/10,hi,.1):
        L=10 if abs(y*2-round(y*2))<.01 else 5; g.line((px(y),m-L,px(y),m),fill=(255,210,0))
        if L==10: g.text((px(y)-9,4),'%.1f'%y,fill=(255,210,0),font=f13)
    for xi in range(20,256,10):
        if lo<xi*.0254<hi: g.line((px(xi*.0254),m+O.height,px(xi*.0254),m+O.height+8),fill=(120,220,255)); g.text((px(xi*.0254)-9,m+O.height+12),'%d'%xi,fill=(120,220,255),font=f13)
    for a_ in np.arange(np.ceil(ar[0]*10)/10,ar[-1],.1): g.line((m-7,py(a_),m,py(a_)),fill=(255,210,0)); g.text((3,py(a_)-7),'%.1f'%a_,fill=(255,210,0),font=f13)
    for ai in range(-215,-110,5):
        q=(43.25-ai)*.0254
        if ar[0]<q<ar[-1]: g.line((m+O.width,py(q),m+O.width+7,py(q)),fill=(120,220,255)); g.text((m+O.width+8,py(q)-7),'%d'%ai,fill=(120,220,255),font=f13)
    g.text((m,m+O.height+30),titre,fill=(210,210,210),font=f13); return F
def local(o,mm):
    g=o.mean(-1); s=45/mm; m=gaussian_filter(g,s); d=g-m; sd=np.sqrt(gaussian_filter(d*d,2.5*s)); v=np.clip(128+48*d/np.maximum(sd,2.5),0,255); return np.stack([v]*3,-1)
def vue(src,p,rot,z0,fl,cote,nom,titre,mm=3.,a0=4.22,a1=6.20,y0=.45,y1=6.42,ga=.75):
    im=np.asarray(Image.open(src).convert('RGB')).astype(float); H,W=im.shape[:2]; sg=-1 if cote=='G' else 1; ys=np.arange(y0,y1,mm/1000); ys=ys if cote=='G' else ys[::-1]; ar=np.arange(a0,a1,mm/1000); Y,X=np.meshgrid(ys,ar); Yc=np.minimum(Y,6.08); z=zinf(X,Yc,z0,fl)+(Y-Yc)*np.tan(np.radians(6.5)); q=proj(p,np.c_[X.ravel(),sg*Y.ravel(),z.ravel()],rot,W,H)
    print(nom,'image box',np.round(q.min(0)),np.round(q.max(0)))
    o=np.stack([map_coordinates(im[...,k],[q[:,1],q[:,0]],order=1,mode='constant').reshape(X.shape) for k in range(3)],-1); lo,hi=np.percentile(o[o.sum(-1)>0],[.5,99.5]); e=np.clip((o-lo)/(hi-lo),0,1)**ga*255
    cadre(e,ys,ar,mm,titre).save(B+'vues/%s.jpg'%nom,quality=92); cadre(local(o,mm),ys,ar,mm,titre+' - local contrast').save(B+'vues/%s_c.jpg'%nom,quality=92)
if __name__=='__main__':
    x=np.load(C+'riat_cam2.npy'); R=B+'TBM700A_XO125_RIAT2019_dessous_train_rentre_6720.jpg'
    vue(R,x[:7],rotR,x[7],x[8],'G','ortho_dessous_RIAT_700A_aile_gauche','LEFT wing seen from below, nose up - TBM 700A no 125, RIAT 2019, gear up, FLAPS AT TAKE-OFF (about 10 deg) : flap parts are 2-6 cm aft of their retracted place')
    vue(R,x[:7],rotR,x[7],x[9],'D','ortho_dessous_RIAT_700A_aile_droite','RIGHT wing seen from below, nose up - TBM 700A no 125, RIAT 2019, gear up, FLAPS AT TAKE-OFF (about 10 deg) : flap parts are 2-6 cm aft of their retracted place')
    x=np.load(C+'fb_cam.npy'); vue(B+'TBM940_D-FBNV_2025-09-24_dessous_train_sorti_4032.jpg',x[:7],rotF,x[7],x[8],'D','ortho_dessous_DFBNV_940_aile_droite','RIGHT wing seen from below, nose up - TBM 940 D-FBNV, 24 Sep 2025, flaps TO, gear down')
