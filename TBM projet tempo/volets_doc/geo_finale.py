# geometrie finale en axes avion : tout est donne par rapport a l axe de rotation C (x vers l arriere, y vers le haut, mm)
import numpy as np, json
def rot(P,deg):                      # sens horaire (bord de fuite vers le bas), x arriere, y haut
    t=np.radians(deg); P=np.atleast_2d(np.asarray(P,float)); return np.c_[P[:,0]*np.cos(t)+P[:,1]*np.sin(t), -P[:,0]*np.sin(t)+P[:,1]*np.cos(t)]
def pol(P): P=np.atleast_2d(P); return np.degrees(np.arctan2(P[:,0],P[:,1])),np.hypot(P[:,0],P[:,1])
u=2.02
# --- rail interne : figure officielle 7.2.5 C redressee, unites -> mm, origine oreille haute
Ci=np.array([189.8,-256.2])*u
I=dict(oreille_haute=(0,0),oreille_basse=(17.1*u,-77.8*u),pivot_verin=(80,-141),galet_av=(253,-95),galet_ar=(376,-75),tourillon_ecrou=(281,-159),bord_av_bas_volet=(200,-148),
 nez_1=(191,-124),nez_2=(317,-49),nez_3=(383,-30),nez_4=(448,-26),nez_5=(527,-34),coin_bas_ar_rail=(545,-208),coin_bas_av_rail=(113,-195),pointe_rail=(329*u,-78*u),haut_rail_av=(-8*u,9.7*u),haut_rail_ar=(209*u,-20.7*u),bas_platine=(300,-204))
def table(D,C,phi,qui):
    r={}
    for n,p in D.items():
        q=rot(np.array(p,float)-C,phi)[0]; a,R=pol(q); r[n]=q; s='%-20s UP (%6.0f,%6.0f) polaire %+6.1f R %5.0f'%(n,*q,a[0],R[0])
        if n in qui:
            for b in (10,34): s+='   %d deg (%6.0f,%6.0f)'%(b,*rot(q,b)[0])
        print(s)
    return r
print('INTERNE phi 8.5  R galets',np.round(pol(np.array([I['galet_av'],I['galet_ar']])-Ci)[1]))
ri=table(I,Ci,8.5,('galet_av','galet_ar','tourillon_ecrou','bord_av_bas_volet','nez_1','nez_2','nez_3','nez_4','nez_5','bas_platine'))
P=ri['pivot_verin']
for b in (0,10,34):
    N=rot(ri['tourillon_ecrou'],b)[0]; v=N-P; print('  verin interne %2d deg : longueur pivot-ecrou %.0f mm, pente %.1f deg'%(b,np.hypot(*v),np.degrees(np.arctan2(v[1],v[0]))))
# --- rail externe : photo de la piece (0.39 mm/px), origine oreille haute
Ce=np.array([269.,-311.]); m=lambda x,y:((x-62)*.39,-(y-280)*.39)
E=dict(oreille_haute=(0,0),oreille_basse=(21,-123),bague=(147,-65),trou1=m(614,515),trou2=m(803,512),petit=m(861,583),acces_1=m(942,462),acces_2=m(1005,487),acces_3=m(903,558),acces_4=m(966,581),pattes_fourche_1=(38,-90),pattes_fourche_2=(72,-96),pattes_fourche_3=(35,-107),pattes_fourche_4=(69,-112),coin_bas_ar_rail=m(1040,617),pointe_rail=m(1251,490))
print('EXTERNE phi 9'); re=table(E,Ce,9.,())
R=281; a0=-17.4+9; 
for n,a in (('galet_av',-17.4),('galet_ar',-1.0),('tourillon_ecrou',-13.4)):
    rr=R if 'galet' in n else 232; q=np.array([rr*np.sin(np.radians(a+9)),rr*np.cos(np.radians(a+9))]); print('  ext %-16s'%n,*['%d deg (%.0f,%.0f)'%(b,*rot(q,b)[0]) for b in (0,10,34)])
print('  course ecrou ext UP-TO %.0f  UP-LDG %.0f ; int UP-TO %.0f UP-LDG %.0f'%(2*232*np.sin(np.radians(5)),2*232*np.sin(np.radians(17)),2*374*np.sin(np.radians(5)),2*374*np.sin(np.radians(17))))
# --- axe : droite ajustee sur les coupes de carenages (RIAT) + decalage mesure sur N883CA
y=np.array([.89,2.89,5.08]); a=np.array([5.713+.005,5.565-.001,5.443+.006]); k=np.polyfit(y,a,1); print('axe bras = %.3f %+.4f y'%(k[1],k[0]),'residus mm',np.round(1000*(a-np.polyval(k,y))))
prof={.82:.367,2.85:.303,5.05:.240}; zs={.82:.987,2.85:1.221,5.05:1.468}
for q in prof:
    b=np.polyval(k,q); z=zs[q]-prof[q]; c=1.765-(1.765-1.120)/5.45*(q-.65); LE=4.325+.25*1.765-.25*c; print('|y| %.2f m (%.1f in) : bras %.3f m  a = %.1f in  corde %.1f %%  peau intrados z %.3f  axe z %.3f m -> y projet %.1f in'%(q,q/.0254,b,43.25-b/.0254,100*(b-LE)/c,zs[q],z,z/.0254-54), ' TE rel axe +%.0f mm'%(1000*(LE+c-b)))
