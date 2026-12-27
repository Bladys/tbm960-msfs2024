import sys; sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ')
from photob import *
print('silhouette du moyeu : rayon du cylindre sur l axe tangent au rayon visuel')
O=C[4]; n=C[1]
def tangent(x,y):
    f,n,A,s,O=C; u,v=px(x,y); r=np.array([(u-750)/f,(500.5-v)/f,1.]); r/=np.linalg.norm(r); w=np.cross(r,n); w/=np.linalg.norm(w); R=abs(O@w)      # distance entre la droite visuelle et l'axe
    # point le plus proche sur l'axe : abscisse x (repere du calage)
    M=np.c_[r,-n,w]; t,xx,_=np.linalg.solve(M,O); return R,xx-L
for q in ((450,445),(500,440),(540,440),(560,440),(500,890),(560,893),(600,880),(430,500),(400,893),(330,515),(275,605),(297,607),(300,803),(345,852),(300,556),(400,560),(420,840),(385,528),(395,845)): print(q,'R %.2f  d %.2f'%tangent(*q))
import collections
from PIL import Image, ImageDraw
S='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ/ref/'
im=Image.open(S+'b_jante.png').convert('RGB').resize((1370,2800),Image.LANCZOS); d=ImageDraw.Draw(im)
def P(dd,a,h): p=mb.proj(C,(L+dd,a,h)); return ((p[0]-747)*685/116*2,(p[1]-643)*1400/237*2)
def cercleP(dd,R,c,a0=0,a1=360):
    t=np.radians(np.linspace(a0,a1,121)); d.line([P(dd,R*np.cos(q),R*np.sin(q)) for q in t],fill=c,width=2)
cercleP(0,4.88,(255,0,0)); cercleP(0,4.70,(255,120,0)); cercleP(.39,4.02,(0,255,0)); cercleP(.44,3.95,(0,255,0)); cercleP(.48,3.89,(0,200,255)); cercleP(.72,3.83,(0,200,255)); cercleP(.76,3.77,(255,0,255)); cercleP(1.77,3.505,(255,255,0)); cercleP(.5,1.48,(255,0,0)); cercleP(0,1.09,(0,255,0)); cercleP(-.25,.74,(255,0,255)); cercleP(1.77,1.5,(0,200,255))
for t in (53,113,173,233,293,353): cercle_=[(3*np.cos(np.radians(t))+.44*np.cos(q),3*np.sin(np.radians(t))+.44*np.sin(q)) for q in np.linspace(0,2*np.pi,40)]; d.line([P(1.77,*q) for q in cercle_],fill=(255,255,0),width=2); d.line([P(1.77,3*np.cos(np.radians(t)),3*np.sin(np.radians(t))),P(1.1,3*np.cos(np.radians(t)),3*np.sin(np.radians(t)))],fill=(255,255,0),width=2)
im.crop((0,0,1370,1400)).save(S+'b_grille_h.png'); im.crop((0,1400,1370,2800)).save(S+'b_grille_b.png'); im.resize((960,1962),Image.LANCZOS).save(S+'b_grille.png')
print('coude : pixels de la photo -> (a,h) dans le plan x')
for nom,p in (('bague jaune/bleue',(560+1255/3,520+290/3)),('embout, haut',(560+1272/3,520+400/3)),('embout, bas',(560+1280/3,520+450/3)),('bleu, haut',(560+1284/3,520+455/3)),('bleu, milieu',(560+1286/3,520+470/3)),('bleu, bas visible',(560+1289/3,520+490/3))):
    print(nom,np.round(p,1),[('x%.1f'%(x+76.26),np.round(mb.pt(C,p,x=x)[1:],2)) for x in (3.3,3.7,4.09,4.5)])
