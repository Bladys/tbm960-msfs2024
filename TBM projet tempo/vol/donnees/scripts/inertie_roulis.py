# [E] Inerties du TBM 960 et efficacité en roulis.
# Deux méthodes croisées : rayons de giration d'avions mesurés, et addition de masses avec la liste d'équipements officielle du TBM 900.
import math, json, os
import numpy as np
from aero import *
SL=14.5939; I_=SL*FT**2
r=lambda x,n=-2: float(round(x,n)) if n>0 else int(round(x,n))
out={}
# ---------- 1. avions comparables (documents ouverts et lus)
C_={'PC-9/A sans carburant':dict(m=1866.1,b=10.124,S=16.29,c=1.65,L=10.14,Ix=2505.9,Iy=6622.2,Iz=8467.1,Ixz=196.9,src='DSTO-TR-0479 (DTIC ADA387483) page 54 du PDF'),
    'PC-9/A avec 400 kg de carburant':dict(m=2266.1,b=10.124,S=16.29,c=1.65,L=10.14,Ix=2505.9+6.177*400,Iy=6622.2+.033*400,Iz=8467.1+6.188*400,Ixz=196.9+.0041*400,src='même document, mêmes formules'),
    'Beech 99, plein complet':dict(m=4036.15,b=13.98,S=26.01,c=1.98,L=13.58,Ix=16900,Iy=23900,Iz=38900,Ixz=3520,src='NASA TM-72863 pages 17-18 du PDF'),
    'Navion':dict(m=85.4*SL,b=33.4*FT,S=180*FT**2,c=5.7*FT,L=8.38,Ix=1048*I_,Iy=3000*I_,Iz=3530*I_,Ixz=0,src='NASA CR-96008 page 106 du PDF')}
out['comparables']=[]
for n,a in C_.items():
    kx,ky,kz=[math.sqrt(a[i]/a['m']) for i in('Ix','Iy','Iz')]
    out['comparables'].append(dict(avion=n,masse_kg=r(a['m'],1),envergure_m=round(a['b'],2),surface_m2=round(a['S'],2),corde_moyenne_m=round(a['c'],2),longueur_m=a['L'],Ixx=r(a['Ix'],0),Iyy=r(a['Iy'],0),Izz=r(a['Iz'],0),Ixz=r(a['Ixz'],0),
        kx_m=round(kx,2),ky_m=round(ky,2),kz_m=round(kz,2),rayon_reduit_x_2kx_sur_b=round(2*kx/a['b'],3),rayon_reduit_y_2ky_sur_L=round(2*ky/a['L'],3),rayon_reduit_z_4kz_sur_bplusL=round(4*kz/(a['b']+a['L']),3),Izz_sur_Ixx_plus_Iyy=round(a['Iz']/(a['Ix']+a['Iy']),3),source=a['src']))
# ---------- 2. masses et bras officiels (liste d'équipements du TBM 900, PIM TBM 900 édition 0 rév. 5 ; moteur : fiche IM.E.008)
# (nom, masse totale kg, bras m, |y| m, page du PDF)
EQ=[('hélice 5 pales et cône',77.6,1.095,0,708),('régulateurs d\'hélice',2.35,1.5,0,708),('moteur PT6A-66D (226,0 kg) ; PT6E-66XT sec 241,8 kg',241.8,2.025,0,709),('silentblocs moteur',2.4,2.025,0,709),
    ('atterrisseur avant',24.3,2.380,0,692),('roue et pneu avant',4.45,2.275,0,693),('groupe hydraulique',4.7,2.15,0,692),('radiateur d\'huile',4.75,2.3,0,711),('huile moteur (PIM 960 p584)',11.2,2.090,0,584),
    ('démarreur-génératrice',14.51,2.815,0,683),('alternateur de secours',5.9,2.663,0,683),('batterie au plomb',39.0,2.85,0,683),('coffret électrique',6.5,3.255,0,683),('pompes et bloc carburant',4.78,3.2,0,689),
    ('atterrisseurs principaux (2)',48.8,5.090,1.85,692),('roues, pneus et freins principaux (2 x 18,45)',36.9,5.190,1.937,692),('sièges avant (2 x 25)',50.0,4.671,.3,685),('commande de volets',7.04,5.55,0,688),
    ('oxygène',10.31,5.76,.5,702),('carburant inutilisable (PIM 960 p584)',27.2,4.700,1.2,584)]
M0,X0=2170.0,4.727      # à vide standard : PIM 960 p16 et exemple p590
m1=sum(e[1] for e in EQ); mx=sum(e[1]*e[2] for e in EQ); i1=sum(e[1]*(e[2]-X0)**2 for e in EQ)+241.8*1.727**2/12
mq,xq=110.0,10.2; mv,xv=480.0,5.0           # empennages, voilure : hypothèses
mf=M0-m1-mq-mv; xf=(M0*X0-mx-mq*xq-mv*xv)/mf   # reste (fuselage, capots, cabine, avionique) : bras imposé par le centrage officiel
sf=1.88                                          # dispersion longitudinale du reste : répartition uniforme sur 6,5 m
iy_b=i1+mq*(xq-X0)**2+mv*((xv-X0)**2+.35**2)+mf*((xf-X0)**2+sf**2)+M0*.25
y=np.linspace(0.65,6.34,2000); c=1.765-(y-.65)*(1.765-1.12)/5.69; tc=.16-(y-.65)*(.16-.133)/5.69
k2v=float((c**2*y**2*np.exp(-y/6)).sum()/(c**2*np.exp(-y/6)).sum())   # masse de voilure proportionnelle à c2, un peu plus lourde à l'emplanture
ix_b=mv*k2v+sum(e[1]*e[3]**2 for e in EQ)+mf*.35+mq*1.5+(241.8+77.6)*.06
print('masses officielles %.0f kg (bras moyen %.2f m) ; reste %.0f kg au bras %.2f m ; k2 voilure %.1f m2'%(m1,mx/m1,mf,xf,k2v))
ix_a=M0*(.229*B/2)**2; iy_a=M0*(.3715*L/2)**2
print('à vide : Ixx %.0f (rayons PC-9/A) / %.0f (addition) ; Iyy %.0f / %.0f'%(ix_a,ix_b,iy_a,iy_b))
IX0=(ix_a+ix_b)/2; IY0=(iy_a+2*iy_b)/3; IZ0=.94*(IX0+IY0)
out['equipements_officiels_TBM900']=[dict(element=e[0],masse_kg=e[1],bras_m=e[2],page_pdf=e[4]) for e in EQ]
out['a_vide']=dict(masse_kg=2170,bras_cg_m=X0,Ixx=r(IX0),Iyy=r(IY0),Izz=r(IZ0),Ixx_bornes=[r(min(ix_a,ix_b)*.85),r(max(ix_a,ix_b)*1.15)],Iyy_bornes=[r(min(iy_a,iy_b)),r(max(iy_a,iy_b)*1.05)],
    methode='Ixx : moyenne de (rayons du PC-9/A ramenés à l\'envergure) = %d et (addition de masses) = %d ; Iyy : un tiers rayons PC-9/A (%d), deux tiers addition de masses avec la liste d\'équipements officielle du TBM 900 et le centrage à vide officiel (%d) ; Izz = 0,94 x (Ixx + Iyy), rapport mesuré sur le PC-9/A (0,93-0,94) et le Beech 99 (0,95)'%(r(ix_a),r(ix_b),r(iy_a),r(iy_b)))
# ---------- 3. carburant : caisson 15-65 % de corde, de y = 0,72 à 5,30 m, amputé par le puits de train en dedans de 2,1 m ; dièdre 6,5°
yt=np.linspace(.72,5.30,3000); dy=yt[1]-yt[0]; ct=1.765-(yt-.65)*(1.765-1.12)/5.69; tt=.16-(yt-.65)*(.16-.133)/5.69
larg=.5*ct*np.where(yt<2.1,.45,1.0); haut=.9*tt*ct; bas=np.tan(math.radians(6.5))*yt-haut/2
V_=float((larg*haut).sum()*dy); ech=.570/V_
print('volume calculé d\'un réservoir : %.0f l pour 570 l officiels'%(V_*1000))
def remplissage(litres):
    lo,hi=-.3,1.2
    for _ in range(60):
        z=(lo+hi)/2; v=float((larg*haut*np.clip((z-bas)/haut,0,1)).sum()*dy)*ech*1000
        if v>litres: hi=z
        else: lo=z
    w=larg*haut*np.clip((z-bas)/haut,0,1); w=w/w.sum(); ym=float((w*yt).sum()); y2=float((w*yt**2).sum()); return ym,y2
out['carburant']=[]
for usg in (292,219,146,73):
    ym,y2=remplissage(usg/2*3.785412); mc=usg*3.785412*.803
    out['carburant'].append(dict(total_usg=usg,masse_kg=r(mc,0),y_moyen_m=round(ym,2),k_x_m=round(math.sqrt(y2),2),Ixx_carburant=r(mc*y2))); print('carburant',out['carburant'][-1])
# ---------- 4. avion chargé
out['charge']=[]
for nom,mt,mc,ch in (('essai 2 984 kg (6 579 lb) : 444 kg de carburant, 370 kg d\'occupants et bagages',2984,444,370),('masse maximale 3 354 kg (7 394 lb) : 789 kg de carburant, 395 kg de charge',3354,789,395),('masse maximale 3 454 kg (7 615 lb) : 889 kg de carburant, 395 kg de charge',3454,889,395)):
    y2=remplissage(mc/2/.803)[1]; ix=IX0+mc*y2+ch*.12; iy=IY0+mc*.12+ch*1.6; iz=.94*(ix+iy)
    out['charge'].append(dict(cas=nom,masse_kg=mt,Ixx=r(ix),Iyy=r(iy),Izz=r(iz),slug_ft2=[r(ix/I_,-1),r(iy/I_,-1),r(iz/I_,-1)])); print(out['charge'][-1])
print('à vide',out['a_vide']['Ixx'],out['a_vide']['Iyy'],out['a_vide']['Izz'],[r(v/I_,-1) for v in (IX0,IY0,IZ0)],'slug.ft2'); out['a_vide']['slug_ft2']=[r(v/I_,-1) for v in (IX0,IY0,IZ0)]
# ---------- 5. roulis : essai AAIB, 69 USG de déséquilibre tenus au plein débattement à 70 KIAS
rho_c=.803*3.785412; cl=[]
for gd,lg in ((140,71),(110,41),(85,16)):
    M_=rho_c*G*(gd*remplissage(gd*3.785412)[0]-lg*remplissage(lg*3.785412)[0])
    for conf in ('UP','LDG'):
        q=.5*RHO0*(interp(70,CAL[conf])*KT)**2; cl.append(M_/(q*S*B)); print('réservoirs %d/%d USG : %.0f N.m, Cl %s %.4f'%(gd,lg,M_,conf,cl[-1]))
Clp=-.51; Cl=.035
out['Cl_plein_braquage']=dict(valeur=Cl,bornes=[round(min(cl),3),round(max(cl),3)],Clp=Clp,methode='essai de vol du constructeur cité par l\'AAIB : 69 USG d\'écart entre réservoirs tenus ailes horizontales à 70 KIAS avec le plein débattement ; le remplissage des deux réservoirs n\'est pas publié, d\'où les bornes')
pb=Cl/abs(Clp); out['pb_2V_plein_braquage']=round(pb,3); print('pb/2V',round(pb,3)); IXE=out['charge'][0]['Ixx']
out['roulis']=[]
for nom,kias,conf,h in (('approche, volets LDG',85,'LDG',500),('montée',124,'UP',3000),('palier',170,'UP',10000),('palier',180,'UP',15000),('palier',230,'UP',10000)):
    V,M,q,rho=cas2(interp(kias,CAL[conf]),h); p=pb*2*V/B; tau=IXE/(q*S*B*B/(2*V)*abs(Clp)); t60=math.radians(60)/p+tau
    out['roulis'].append(dict(cas=nom,kias=kias,alt_ft=h,taux_etabli_deg_s=r(math.degrees(p),0),constante_de_temps_s=round(tau,2),temps_pour_60_deg_s=round(t60,1))); print(out['roulis'][-1])
out['reglement_roulis']=dict(decollage_s={str(w):round(min(10,(w+500)/1300),2) for w in (6579,7394,7615)},approche_s={str(w):round(min(7,(w+2800)/2200),2) for w in (6250,6579,7110)})
# ---------- 6. dérivées estimées par formules classiques (surfaces et bras officiels TBM 700/850)
def cla(A,M=.2,kap=.97): be=math.sqrt(1-M*M); return 2*math.pi*A/(2+math.sqrt(4+(A*be/kap)**2))
aw,at=cla(AR),cla(5.034); lt=5.58; VH=4.879*lt/(S*C); de=2*aw/(math.pi*AR)*.9
a_tot=aw+at*4.879/S*(1-de)*.95; cmq=-2*at*VH*lt/C*.95*1.1; cmad=-2*at*VH*lt/C*.95*de
lv=5.3; Vv=3.092*lv/(S*B); av=cla(1.481*1.55); cnr=-2*av*Vv*lv/B*.95-.02; cnb=av*Vv*.95-.07
cmde=-at*VH*.95*.62; cndr=-av*Vv*.95*.55
xn=.50; cma=-a_tot*(xn-.28)
out['derivees_E']=dict(CLa_voilure=round(aw,2),CLa_avion=round(a_tot,2),CLa_avion_par_deg=round(math.radians(a_tot),4),deflexion_dEps_dAlpha=round(de,2),volume_empennage_horizontal=round(VH,2),bras_empennage_m=lt,Cmq=r(cmq,0),Cm_alpha_point=r(cmad,0),Cm_delta_profondeur=round(cmde,2),
    point_neutre_pct_corde=[44,56],Cm_alpha_au_centrage_28pct=round(cma,2),Cm_alpha_bornes=[round(-a_tot*(.56-.28),2),round(-a_tot*(.44-.28),2)],volume_derive=round(Vv,3),bras_derive_m=lv,Cnr=round(cnr,2),Cn_beta=round(cnb,3),Cn_delta_direction=round(cndr,3),Clp=Clp,Cl_plein_braquage_gauchissement=Cl)
print(out['derivees_E'])
# ---------- 7. modes propres au point d'essai (ordre de grandeur)
out['modes_E']=[]
for nom,kias,conf,h in (('croisière d\'essai',180,'UP',15000),('montée',124,'UP',5000),('approche',85,'LDG',1000)):
    V,M,q,rho=cas2(interp(kias,CAL[conf]),h); m=2984.0; Ix,Iy,Iz=[out['charge'][0][k] for k in('Ixx','Iyy','Izz')]
    Za=q*S*a_tot/(m*V); Mq=q*S*C*C/(2*V)*cmq/Iy; Mad=q*S*C*C/(2*V)*cmad/Iy; Ma=q*S*C*cma/Iy
    wn=math.sqrt(-Ma-Mq*Za); ze=(Za-Mq-Mad)/(2*wn); Tph=math.sqrt(2)*math.pi*V/G
    Nb=q*S*B*cnb/Iz; Nr=q*S*B*B/(2*V)*cnr/Iz; Yb=-q*S*.6/(m*V); wd=math.sqrt(Nb-Yb*Nr); zd=-(Nr+Yb)/(2*wd)
    out['modes_E'].append(dict(cas=nom,kias=kias,alt_ft=h,courte_periode_puls_rad_s=round(wn,1),courte_periode_amortissement=round(ze,2),phugoide_periode_s=r(Tph,0),roulis_hollandais_periode_s=round(2*math.pi/(wd*math.sqrt(max(.01,1-zd*zd))),1),roulis_hollandais_amortissement_sans_dihedre=round(zd,2))); print(out['modes_E'][-1])
json.dump(out,open(os.path.join(ICI,'inertie.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1)
