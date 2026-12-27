# derniers chiffres a citer : axe moyen (deux cameras), positions projet, deplacement lateral, course des verins, longueurs de carenages sur le TBM 960 F-HAHF
import numpy as np
for y,p in ((.82,.365),(2.85,.305),(5.05,.245)):
    b=5.750-.0635*y; c=1.8421-(1.8421-1.120)/6.0805*y; LE=4.7695-.25*c
    print('|y| %.2f m x %.1f in bras %.3f m a %.1f in corde %.1f%% sous intrados %.0f mm = %.1f in'%(y,y/.0254,b,43.25-b/.0254,100*(b-LE)/c,1000*p,p/.0254))
e=np.array([-.0635,.986,.149]); e/=np.linalg.norm(e); print('axe : montee %.1f deg, vers l avant %.1f deg'%(np.degrees(np.arctan2(e[2],e[1])),np.degrees(np.arctan2(-e[0],e[1]))))
def tourne(r,deg):
    t=np.radians(deg); r=np.array(r,float); return np.cos(t)*r+np.sin(t)*np.cross(e,r)+(1-np.cos(t))*e*(e@r)
for n,r in (('interne nez',(.127,0,.474)),('interne BF',(.363,0,.408)),('externe BF',(.258,0,.260)),('externe galets',(0,0,.27))):
    print(n,'LDG deplacement (arriere, vers le bout, haut) mm',np.round(1000*(tourne(r,34)-np.array(r))),' TO',np.round(1000*(tourne(r,10)-np.array(r))))
P=np.array([-249.,409.]); N=lambda a:370*np.array([np.sin(np.radians(-8.4+a)),np.cos(np.radians(-8.4+a))]); L=lambda a:np.hypot(*(N(a)-P)); print('verin interne mm/deg :',[round((L(a+1)-L(a)),2) for a in (0,5,10,20,33)],'total',round(L(34)-L(0)),'UP-TO',round(L(10)-L(0)))
for n,px,mm in (('interne',112,366),('central',106,321),('externe',122,277)): print(n,'echelle F-HAHF',round(px/mm*1000),'px/m')
