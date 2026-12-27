import sys; sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/moteur/m')
from cyl import *
from PIL import Image
W='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/moteur/'
TH,A0,R0=30.0,-55.55,9.03
r=np.array([np.cos(np.radians(TH)),np.sin(np.radians(TH)),0]); t=np.array([-r[1],r[0],0]); P0=r*R0+np.array([0,0,A0])
def uv(n,u):
    o,d=ray(n,u); k=((P0-o)@r)/(d@r); X=o+d*k; return round(-(X[2]-A0),2), round(float((X-P0)@t),2)
f=lambda x,y:(660+x/2.407,280+y/2.407); g=lambda x,y:(860+x/2.4375,380+y/2.4375)
for nom,u in (('892 rouge/vert',f(335,345)),('892 vert bas visible gauche',f(330,700)),('892 vert bas droite',f(500,708)),('892 rouge bas haut',f(360,1072)),('892 rouge bas bas',f(400,1108)),('892 vis h g',f(338,378)),('892 vis m g',f(326,594)),('892 vis m d',f(482,608)),('892 point a',f(325,490)),('892 point b',f(527,505)),('892 point c',f(301,707)),('892 bord gauche',f(290,500)),('892 vert g',f(303,500)),('892 vert d',f(532,520)),('892 lisere d',f(548,520))): print(nom,uv('892',u))
for nom,u in (('880 haut disque',g(510,193)),('880 disque gauche',g(405,250)),('880 disque droite',g(607,330)),('880 trait noir ext',g(630,330)),('880 lisere ext',g(662,330)),('880 vis haut',g(510,238)),('880 rouge/vert bord g',g(330,420)),('880 rouge/vert au centre',g(470,470)),('880 vis droite',g(500,487)),('880 fente g',g(385,560)),('880 fente d',g(432,560)),('880 vert bord g',g(290,640)),('880 vert bord d',g(545,560))): print(nom,uv('880',u))
a=np.asarray(Image.open(W+'w880.png').convert('RGB')).astype(float); b=np.asarray(Image.open(W+'w892.png').convert('RGB')).astype(float)
s=lambda I,u,k=1: I[int(u[1])-k:int(u[1])+k+1,int(u[0])-k:int(u[0])+k+1].reshape(-1,3).mean(0).round()
for nom,u in (('lisere',g(640,300)),('lisere2',g(560,195)),('rouge',g(560,400)),('vert',g(320,520)),('vert2',g(470,560)),('fente',g(410,540)),('reservoir pres',g(700,520)),('reservoir haut',g(600,90)),('face plenum',g(230,120)),('bande',g(330,170)),('nervure',g(770,520))): print('880',nom,s(a,u))
for nom,u in (('vert',f(420-90,440)),('bande claire',f(200,500)),('creux',f(268,560)),('face',f(90,500)),('lisere g',f(297,560)),('rouge',f(335,325))): print('892',nom,s(b,u))
