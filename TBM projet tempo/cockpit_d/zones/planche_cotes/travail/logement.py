import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("frein_mes.py",encoding="utf-8").read().split("t=np.linspace(0,2*np.pi,181)")[0])
from PIL import Image, ImageDraw
t=np.linspace(0,2*np.pi,361); a=Image.open("rendus/sup_E_frein_nu.png").convert("RGB"); d=ImageDraw.Draw(a)
def L(p,c,w=2): d.line([tuple(v) for v in px(p)],fill=c,width=w)
C=lambda yc,r,z: np.c_[r*np.cos(t),yc+r*np.sin(t),np.full(361,z)]
L(C(0,11.2,9.9),(255,60,60)); L(C(2.1,11.2,9.9),(60,255,60)); L(C(2.1,10.6,9.9),(255,255,0)); L(C(2.1,9.75,17.45),(0,200,255)); L(C(2.1,9.75,7.6),(0,120,255))
# lame : contour du profil (plan x'=-2.4 et +2.4), coin haut a 16.0
pr=[(-15.15,21.5),(-15.15,27.3),(-14.4,28.7),(-12.9,29.3),(-8.8,29.55),(-4.7,29.55),(2.7,29.1),(10,28.1),(14.2,27.1),(15.5,26.2),(16.0,24.8),(16.0,21.5)]
for x,c in ((-2.0,(255,120,255)),(2.0,(255,200,120))): L([(x,2.1+s,z) for s,z in pr],c)
a.crop((150,250,1300,1500)).save("rendus/z_logement.png")
