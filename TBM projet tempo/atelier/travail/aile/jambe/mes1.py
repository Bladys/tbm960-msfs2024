import redresse as rd, numpy as np, sys
sys.path[:0]=['C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile']
from PIL import Image
import mouv_aile_jambe as MV, cotes_aile as G
np.set_printoptions(suppress=True,precision=2,linewidth=170)
I=np.asarray(Image.open(rd.D+'photos/daher_trappe_basse_b.jpg').convert('L'),float)
# bord gauche du fut, ligne par ligne : plus fort gradient entre x=790 et 815
f,n,A,s,O=rd.CB; R=np.stack([n,A,s]); c=-R@O-np.array([0,0,rd.H0B])
def rayon(p):  # direction du rayon dans le repere jambe
    v=np.array([(p[0]-750)/f,-(p[1]-500.5)/f,1.0]); return R@v
def plan_u(p,g):  # intersection avec u = g(d) lineaire : u=a+b d
    a,b=g; v=rayon(p); t=(a+b*c[1]-c[0])/(v[0]-b*v[1]); return c+t*v
def rayon_axe(p):  # distance du rayon a l'axe du fut et hauteur
    v=rayon(p); w=np.array([v[0],v[1]]); k=np.array([c[0],c[1]]); t=-(k@w)/(w@w); q=k+t*w; return np.hypot(*q), c[2]+t*v[2]
print('fut : hauteur, rayon (bord gauche photo b)')
for y in range(110,392,8):
    L=I[y-1:y+2,788:818].mean(0); g=np.abs(np.diff(L)); k=g.argmax(); w=g[max(k-2,0):k+3]; x=788.5+k-min(k,2)+(w*np.arange(len(w))).sum()/w.sum()+.5; r,h=rayon_axe((x,y)); print('h %.2f R %.2f (x %.1f, contraste %.0f)'%(h,r,x,g[k]),end=' ; ')
print()
U0,KU=-.1066,.1076
for nom,w,pts in (('arete exterieure du chant avant',.85,[(934,245),(960,217),(980,195.5),(1000,173.6),(1020,151.5),(1050,119.5)]),('arete fuselage du chant avant',-.85,[(912.9,227.9),(930,210.5),(950,190.7),(980,157),(1000,137),(1019,112)]),('arete fuselage de la fenetre',-.85,[(920.7,196.4),(940,173.6),(960,150.5),(971.4,137.9)])):
    P=np.array([plan_u(p,(U0+w,KU)) for p in pts]); k=np.polyfit(P[:,1],P[:,2],1); print(nom,'pente %.3f'%k[0],'h a d=6 : %.2f, d=14 : %.2f'%(np.polyval(k,6),np.polyval(k,14))); print(P)
for nom,p,u in (('bossage rond',(927.3,310.5),.60),('nervure avant, milieu',(921,270),.55),('vis laiton',(884.5,310.5),.2),('bouchon patte',(878,342),-.28),('graisseur',(895.5,360.5),0),('rondelle g',(870.5,356),-1.23),('rondelle d',(919,355),1.23),('oeil fuselage haut',(844.6,361.5),-2.28)):
    print(nom,'pour u = %.2f :'%u,plan_u(p,(u,0)))
print('anneau modele a .64',MV.anneau(.64)[0],rd.pb(MV.anneau(.64)[0][[0,2,1]]),'photo (972.6,382.1) -> ',plan_u((972.6,382.1),(1.8,0)))
