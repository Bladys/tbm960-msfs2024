import warnings, sys; warnings.filterwarnings("ignore"); sys.path.insert(0,'volets_doc')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from ell import G, pts
from rectif import plan
D="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"; OUT=D+'volets_documents/'
F=lambda n: ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n)
u=2.02; Ci=np.array([189.8,-256.2]); PH=8.5
def rot(P,deg):
    t=np.radians(deg); P=np.atleast_2d(np.asarray(P,float)); return np.c_[P[:,0]*np.cos(t)+P[:,1]*np.sin(t), -P[:,0]*np.sin(t)+P[:,1]*np.cos(t)]
S=2.0; W,H=2300,1560; ox,oy=800,1360            # C en (ox,oy), 2 px par mm
px=lambda P:[(ox+S*a,oy-S*b) for a,b in np.atleast_2d(P)]
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def fig(g):    # unites figure -> axes avion / C, mm
    return rot((g-Ci)*u,PH)
def trace(ks,col,w,ang=0,larg=None):
    for k in ks:
        g=G[k]
        if g.get('color')==(1,1,1): continue
        for it in g['items']:
            P=pts(it)
            if P is None: continue
            q=rot(fig(plan(P)),ang) if ang else fig(plan(P)); d.line(px(q),fill=col,width=w)
rail=[k for k in range(209,253) if not (228<=k<=228)]
trace([k for k in range(210,260) if k not in (228,234,247,248,249)],(70,70,70),2)
# platine de chariot + profil de nez du volet aux trois positions
for ang,col,nom in ((0,(0,90,200),'UP 0'),(10,(0,150,60),'TO 10'),(34,(210,40,20),'LDG 34')):
    trace((234,),col,4,ang); trace((190,191,194,196,197,247,204),col,2,ang)
    for a in (-8.7,7.5):
        t=np.radians(a+ang); c=442*np.array([np.sin(t),np.cos(t)]); x,y=px(c)[0]; r=21*S; d.ellipse([x-r,y-r,x+r,y+r],outline=col,width=3)
    N=rot([(-48,370)],ang)[0]; x,y=px(N)[0]; d.ellipse([x-9,y-9,x+9,y+9],fill=col)
    d.line(px([(-244,417),N]),fill=col,width=2)
    # dessous et bord de fuite du volet (dessous droit entre le pied du nez et le bord de fuite, estime)
    te=np.array([361,428.]); pied=np.array([-127,393.]); d.line(px(rot([pied,te],ang)),fill=col,width=2); d.line(px(rot([(213,457),te],ang)),fill=col,width=2)
    q=px(rot([te],ang))[0]; d.text((q[0]+8,q[1]-12),nom+' deg',fill=col,font=F(26))
    # carenage mobile : dessous 262 mm au-dessus de l axe, avant a +8 mm, longueur 366
    m=rot([(8,342),(8,262),(374,259),(415,330)],ang); d.line(px(m),fill=col,width=3)
# carenage fixe, peau intrados, axe
d.line(px([(0,358),(0,262),(-60,264),(-150,278),(-260,330),(-300,372)]),fill=(0,0,0),width=4)
d.line(px([(-154,391),(-330,378)]),fill=(0,0,0),width=6)
x,y=px((0,0))[0]; d.line([(x-40,y),(x+40,y)],fill=(200,0,200),width=4); d.line([(x,y-40),(x,y+40)],fill=(200,0,200),width=4); d.ellipse([x-14,y-14,x+14,y+14],outline=(200,0,200),width=4)
d.text((x+50,y-16),'AXE DE ROTATION C (79 % de corde)',fill=(200,0,200),font=F(28))
for a in range(-20,51,10):
    t=np.radians(a); c=np.array([np.sin(t),np.cos(t)]); d.line(px([c*20,c*60]),fill=(200,0,200),width=1)
d.line(px([(0,0),(0,262)]),fill=(200,0,200),width=1); d.text((x+8,oy-S*130),'262',fill=(200,0,200),font=F(24))
for i in range(-350,701,50):
    X=ox+S*i; d.line([(X,H-60),(X,H-(48 if i%100 else 38))],fill=(0,0,0),width=2)
    if i%100==0: d.text((X-18,H-34),str(i),fill=(0,0,0),font=F(22))
for i in range(0,651,50):
    Y=oy-S*i; d.line([(10,Y),(22 if i%100 else 32,Y)],fill=(0,0,0),width=2)
    if i%100==0: d.text((38,Y-12),str(i),fill=(0,0,0),font=F(22))
d.text((20,14),'Rail INTERNE du volet, axes avion (mm, arriere vers la droite, haut vers le haut), origine = axe de rotation',fill=(0,0,0),font=F(30))
d.text((20,54),'trait gris = figure officielle 7.2.5 C redressee et inclinee de 8,5 deg ; echelle +-4 %, inclinaison +-2 deg ; peau, dessous du volet et carenages : estimation',fill=(90,90,90),font=F(24))
im.save(OUT+'rail_interne_axes_avion_UP_TO_LDG.png'); print(im.size)
# --- rail externe : la photo de la piece tournee de 9 deg, meme repere
R=Image.open(D+'volets_photos/bas_N101NX/rail_externe_RH_T700A5755054001_2150904.jpg').convert('RGB')
S=3.0; W,H=1900,1330; ox,oy=850,1200; k=.39
t=np.radians(9.0); c,s=np.cos(t),np.sin(t)
# pixel sortie -> mm axes avion -> rotation inverse -> px photo
# x=(X-ox)/S ; y=(oy-Y)/S ; piece : xp=x c - y s ; yp=x s + y c ; u=752.1+xp/k ; v=1078.5-yp/k
A=(c/(S*k), s/(S*k), 752.1-(ox*c+oy*s)/(S*k), -s/(S*k), c/(S*k), 1078.5+(ox*s-oy*c)/(S*k))
im=R.transform((W,H),Image.AFFINE,A,resample=Image.BICUBIC,fillcolor=(255,255,255)); d=ImageDraw.Draw(im)
def P2(q): return [(ox+S*a,oy-S*b) for a,b in np.atleast_2d(q)]
for r in (268.4,294): d.line(P2([(r*np.sin(np.radians(a)),r*np.cos(np.radians(a))) for a in np.arange(-10,44,.5)]),fill=(255,0,255),width=2)
for ang,col,nom in ((0,(60,150,255),'UP 0'),(10,(0,220,90),'TO 10'),(34,(255,70,40),'LDG 34')):
    for a in (-8.4,8.0):
        q=281*np.array([np.sin(np.radians(a+ang)),np.cos(np.radians(a+ang))]); x,y=P2(q)[0]; r=12.5*S; d.ellipse([x-r,y-r,x+r,y+r],outline=col,width=5)
    m=rot([(6,215),(6,150),(283,152),(335,205)],ang); d.line(P2(m),fill=col,width=5); q=P2(m)[2]; d.text((q[0]-60,q[1]+8),nom+' deg',fill=col,font=F(30))
    n=232*np.array([np.sin(np.radians(-4.4+ang)),np.cos(np.radians(-4.4+ang))]); x,y=P2(n)[0]; d.ellipse([x-10,y-10,x+10,y+10],fill=col)
d.line(P2([(0,240),(0,150),(-80,158),(-200,205)]),fill=(255,255,0),width=5)
x,y=ox,oy; d.line([(x-45,y),(x+45,y)],fill=(255,0,255),width=5); d.line([(x,y-45),(x,y+45)],fill=(255,0,255),width=5); d.text((x+55,y-18),'AXE C',fill=(255,0,255),font=F(34))
d.rectangle([0,0,W,84],fill=(255,255,255)); d.text((16,8),'Rail EXTERNE reel (T700A5755054001) incline de 9 deg, axes avion, origine = axe ; 3 px = 1 mm',fill=(0,0,0),font=F(30))
d.text((16,46),'cercles = galets, points = tourillon d ecrou de verin, trait jaune = carenage fixe, couleurs = carenage mobile (estimation)',fill=(90,90,90),font=F(24))
for i in range(-250,350,50):
    X=ox+S*i; d.line([(X,H-40),(X,H-(28 if i%100 else 20))],fill=(0,0,0) if i>-9999 else 0,width=3); d.text((X-18,H-20),str(i) if i%100==0 else '',fill=(255,255,255),font=F(18))
im.save(OUT+'rail_externe_reel_axes_avion_UP_TO_LDG.png'); print(im.size)
