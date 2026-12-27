"""Where is the recess of the tank air vent on the 940 / 960 ? crop of the original picture round the place where the 700A has it"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from ortho_dessous import *
from PIL import ImageEnhance
x=np.load(C+'fb_cam.npy'); S=B+'TBM940_D-FBNV_2025-09-24_dessous_train_sorti_4032.jpg'; im=Image.open(S).convert('RGB'); W,H=im.size
P=lambda Y,X:proj(x[:7],np.array([[X,Y,zinf(np.array([X]),np.array([Y]),x[7],x[8])[0]]]),rotF,W,H)[0]
for n,Y,X in (('700A recess',5.42,4.89),('bullet',5.24,4.97),('T probe place',5.52,5.03),('5-screw panel',5.52,4.62)): print(n,np.round(P(Y,X),1))
a=np.array([P(Y,X) for Y,X in ((5.0,4.5),(5.9,4.5),(5.0,5.25),(5.9,5.25))]); b=(int(a[:,0].min()),int(a[:,1].min()),int(a[:,0].max()),int(a[:,1].max())); print(b)
c=im.crop(b); z=1700/c.size[0]; c=c.resize((1700,int(c.size[1]*z)),Image.LANCZOS); c=ImageEnhance.Contrast(ImageEnhance.Brightness(c).enhance(1.2)).enhance(2.2)
from PIL import ImageDraw
d=ImageDraw.Draw(c)
for n,Y,X in (('700A recess',5.42,4.89),('bullet',5.24,4.97),('T',5.52,5.03),('5s',5.52,4.62)): u,v=(P(Y,X)-b[:2])*z; d.line((u-6,v-60,u-6,v-40),fill=(255,0,0)); d.text((u-20,v-76),n,fill=(255,0,0))
c.save(B+'vues/fbnv_prise_naca.jpg',quality=93); print(c.size)
