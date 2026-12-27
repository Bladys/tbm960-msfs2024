import warnings, sys, io, contextlib; warnings.filterwarnings("ignore"); sys.path.insert(0,'volets_doc'); sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import aile_off as A
with contextlib.redirect_stdout(io.StringIO()):
    from ell import G, pts
    from rectif import plan
D="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"; OUT=D+'volets_documents/'
F=lambda n: ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n)
def rot(P,deg):
    t=np.radians(deg); P=np.atleast_2d(np.asarray(P,float)); return np.c_[P[:,0]*np.cos(t)+P[:,1]*np.sin(t), -P[:,0]*np.sin(t)+P[:,1]*np.cos(t)]
ST={'interne':(.82,5.714,.374),'central':(2.85,5.584,.310),'externe':(5.05,5.443,.2415)}
sec={}
for n,(y,b,p) in ST.items():
    (au,zu),(al,zl)=A.section(y); o=np.argsort(al); zc=np.interp(b,al[o],zl[o])-p
    te=np.array([1000*(au.max()-b),1000*((zu[np.argmax(au)]+zl[np.argmax(al)])/2-zc)]); sec[n]=(1000*(np.c_[au,zu]-[b,zc]),1000*(np.c_[al,zl]-[b,zc]),te)
    q=[rot(te,a)[0]-te for a in (10,34)]; e=1000*np.array([5.605-.055*y-b,0]); 
    print('%-8s bord de fuite / axe (%.0f,%.0f) ; deplacement TO (%.0f,%.0f) LDG (%.0f,%.0f) ; bord ar peau intrados x %.0f ; levre extrados x %.0f'%(n,*te,*q[0],*q[1],e[0],te[0]-({'interne':277,'central':235,'externe':190}[n])))
u=2.0; Ci=np.array([189.8,-256.2]); PH=7.5
S=2.0; W,H=2300,1500; ox,oy=800,1340
px=lambda P:[(ox+S*a,oy-S*b) for a,b in np.atleast_2d(P)]
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im); fig=lambda g: rot((np.atleast_2d(g)-Ci)*u,PH)
U,L,te=sec['interne']
d.line(px(U[(U[:,0]>-390)]),fill=(170,170,170),width=5); d.line(px(L[(L[:,0]>-390)]),fill=(170,170,170),width=5)
for k in list(range(209,227))+list(range(229,234))+list(range(235,247))+list(range(250,253)):
    g=G[k]
    if g.get('color')==(1,1,1) or k==228: continue
    for it in g['items']:
        P=pts(it)
        if P is not None: d.line(px(fig(plan(P))),fill=(60,60,60),width=3)
T=lambda l:np.array([[(a*1.25-230)/6.6,(420-b*1.25)/6.6] for a,b in l])
nez=T([(1632,470),(1560,458),(1430,451),(1340,451),(1260,458),(1190,470),(1120,487),(1060,507),(1000,530),(930,560),(840,607),(800,650),(775,690),(757,730),(753,745),(760,758),(785,777)])+np.array([-8.9,5.9])
pla=T([(890,562),(1280,497),(1303,503),(1312,520),(1298,552),(1307,642),(1333,672),(1328,693),(1310,700),(1240,703),(1180,725),(1130,770),(1060,855),(1035,862),(950,873),(935,866),(800,735),(788,715),(792,690),(850,585),(890,562)])+np.array([-13.2,8.7])
for ang,col,nom in ((0,(0,90,200),'UP 0'),(10,(0,150,60),'TO 10'),(34,(210,40,20),'LDG 34')):
    c=rot(np.vstack([fig(nez)[:1]*0+te,fig(nez)]),ang); d.line(px(c),fill=col,width=5); p=fig(nez)[-1]; d.line(px(rot([p,te],ang)),fill=col,width=5)
    d.line(px(rot(fig(pla),ang)),fill=col,width=2)
    for a in (-9.7,6.5):
        t=np.radians(a+ang); x,y=px(437.5*np.array([np.sin(t),np.cos(t)]))[0]; r=12.5*S; d.ellipse([x-r,y-r,x+r,y+r],outline=col,width=4)
    N=rot([(-54,366)],ang)[0]; x,y=px(N)[0]; d.ellipse([x-9,y-9,x+9,y+9],fill=col); d.line(px([(-249,409),N]),fill=col,width=2)
    q=px(rot([te],ang))[0]; d.text((q[0]+10,q[1]-14),nom+' deg',fill=col,font=F(28))
    d.line(px(rot([(8,385),(8,268),(374,265),(415,330)],ang)),fill=col,width=3)
d.line(px([(0,375),(0,268),(-60,270),(-150,284),(-260,335),(-300,362)]),fill=(0,0,0),width=4)
x,y=px((0,0))[0]; M=(200,0,200); d.line([(x-40,y),(x+40,y)],fill=M,width=4); d.line([(x,y-40),(x,y+40)],fill=M,width=4); d.ellipse([x-14,y-14,x+14,y+14],outline=M,width=4)
d.text((x+50,y-16),'AXE DE ROTATION : 79 % de corde, 374 mm sous l intrados',fill=M,font=F(28)); d.line(px([(0,0),(0,374)]),fill=M,width=1)
for i in range(-350,701,50):
    X=ox+S*i; d.line([(X,H-60),(X,H-(48 if i%100 else 38))],fill=0,width=2)
    if i%100==0: d.text((X-18,H-34),str(i),fill=0,font=F(22))
for i in range(0,601,50):
    Y=oy-S*i; d.line([(10,Y),(22 if i%100 else 32,Y)],fill=0,width=2)
    if i%100==0: d.text((38,Y-12),str(i),fill=0,font=F(22))
d.text((20,8),'Rail INTERNE du volet en axes avion (mm, arriere a droite), origine = axe de rotation, |y| = 0,82 m',fill=0,font=F(30))
d.text((20,46),'gris fonce : figure officielle 7.2.5 C redressee (2,00 mm/unite +-4 %, inclinee de 7,5 +-2 deg) ; gris clair : profil NACA 430xx approche ; noir : carenage fixe ; couleurs : volet, chariot, galets, verin, carenage mobile',fill=(90,90,90),font=F(20))
im.save(OUT+'rail_interne_axes_avion_UP_TO_LDG.png'); print(im.size)
# --- externe
R=Image.open(D+'volets_photos/bas_N101NX/rail_externe_RH_T700A5755054001_2150904.jpg').convert('RGB'); S=3.0; W,H=2000,1290; ox,oy=850,1160; k=.375
t=np.radians(9.0); c,s=np.cos(t),np.sin(t); M6=(c/(S*k), s/(S*k), 752.1-(ox*c+oy*s)/(S*k), -s/(S*k), c/(S*k), 1078.5+(ox*s-oy*c)/(S*k))
im=R.transform((W,H),Image.AFFINE,M6,resample=Image.BICUBIC,fillcolor=(255,255,255)); d=ImageDraw.Draw(im); P2=lambda q:[(ox+S*a,oy-S*b) for a,b in np.atleast_2d(q)]
U,L,te=sec['externe']; d.line(P2(U[U[:,0]>-270]),fill=(0,220,255),width=4); d.line(P2(L[L[:,0]>-270]),fill=(0,220,255),width=4)
for ang,col,nom in ((0,(60,150,255),'UP 0'),(10,(0,200,80),'TO 10'),(34,(255,70,40),'LDG 34')):
    for a in (-8.4,8.0):
        x,y=P2(270*np.array([np.sin(np.radians(a+ang)),np.cos(np.radians(a+ang))]))[0]; r=12.5*S; d.ellipse([x-r,y-r,x+r,y+r],outline=col,width=5)
    m=rot([(8,238),(8,150),(285,152),(335,205)],ang); d.line(P2(m),fill=col,width=5); q=P2(m)[2]; d.text((q[0]-60,q[1]+8) if ang<34 else (1240,790),nom+' deg',fill=col,font=F(30))
    x,y=P2(222*np.array([np.sin(np.radians(-4.4+ang)),np.cos(np.radians(-4.4+ang))]))[0]; d.ellipse([x-11,y-11,x+11,y+11],fill=col)
d.line(P2([(0,240),(0,150),(-80,158),(-200,205)]),fill=(255,220,0),width=5); x,y=ox,oy; M=(255,0,255); d.line([(x-45,y),(x+45,y)],fill=M,width=5); d.line([(x,y-45),(x,y+45)],fill=M,width=5); d.text((x+55,y-18),'AXE DE ROTATION',fill=M,font=F(32))
d.rectangle([0,0,W,80],fill=(255,255,255)); d.text((16,6),'Rail EXTERNE reel (T700A5755054001, 0,375 mm/px +-4 %) incline de 9 deg, axes avion, origine = axe, |y| = 5,05 m, 3 px = 1 mm',fill=0,font=F(28))
d.text((16,44),'cyan : profil approche ; cercles : galets ; points : tourillon de l ecrou du verin ; jaune : carenage fixe ; couleurs : carenage mobile (estimation)',fill=(90,90,90),font=F(24))
d.rectangle([0,H-56,W,H],fill=(255,255,255))
for i in range(-250,381,50):
    X=ox+S*i; d.line([(X,H-56),(X,H-(44 if i%100 else 36))],fill=0,width=3)
    if i%100==0: d.text((X-18,H-32),str(i),fill=0,font=F(22))
im.save(OUT+'rail_externe_reel_axes_avion_UP_TO_LDG.png'); print(im.size)
