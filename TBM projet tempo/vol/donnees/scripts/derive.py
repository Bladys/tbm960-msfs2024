# Grandeurs déduites [E] : CLmax, polaire, rendement d'hélice, puissances nécessaires, plané, décollage, atterrissage, roulis, inerties.
import numpy as np, json, math
from aero import *
from polaire2 import utile2,debit_droite
P_=json.load(open(os.path.join(ICI,'param.json'))); CD0,K,S0,S1,KAP=[P_[k] for k in('CD0','K','S0','S1','KAP')]
R_={'polaire':{'CD0':round(CD0,4),'k':K,'e':round(1/(math.pi*AR*K),2),'kappa':round(KAP,3),'s0':round(S0,5)}}
def W(lb): return lb*LB*G
def T_(P,V,h=0,disa=0):
    T,p,rho,a=atm(h,disa); return float(utile2(P,V,rho,a,KAP,S0,S1)[1][0])
# ---------- 1. CLmax depuis p422 (KCAS)
DEC={'UP':{4850:(66,71,79,93),5512:(71,76,84,100),6579:(76,82,90,107),7394:(83,89,99,119)},
     'TO':{4850:(63,68,75,89),5512:(67,72,80,95),6579:(72,77,86,102),7394:(77,83,92,109)},
     'LDG':{4850:(53,57,63,75),5512:(57,61,68,81),6579:(61,66,73,86),7394:(65,70,77,92)}}
R_['CLmax']={}
for c,t in DEC.items():
    R_['CLmax'][c]={}
    for m,v in t.items():
        R_['CLmax'][c][m]=[round(W(m)/math.cos(math.radians(phi))/(.5*RHO0*(k*KT)**2*S),2) for phi,k in zip((0,30,45,60),v)]
    tous=[x for l in R_['CLmax'][c].values() for x in l]; R_['CLmax'][c]['moyenne']=round(float(np.mean(tous)),2); print('CLmax',c,R_['CLmax'][c])
# ---------- 2. rendement
print('--- eta'); R_['eta']=[]
for h in (0,10000,20000,28000):
    for tr in (100,60,30):
        l=[]
        for kt in (60,80,100,125,150,175,200,250,300,330):
            V=kt*KT; T=T_(tr/100*P100,V,h); l.append((kt,round(T*V/(tr/100*P100),3),round(T)))
        R_['eta'].append({'alt_ft':h,'trq':tr,'points':[{'ktas':a_,'J':round(a_*KT/(N100*D_H),2),'eta':b_,'traction_N':c_} for a_,b_,c_ in l]}); print(h,tr,l)
CP=P100/(RHO0*N100**3*D_H**5); print('CP 100 %% au niveau mer %.3f, FL280 98 %% %.3f ; J 124 KTAS %.2f, 326 KTAS %.2f'%(CP,CP*.98*RHO0/atm(28000)[2],124*KT/(N100*D_H),326*KT/(N100*D_H)))
# ---------- 3. volets et train
inc={}
for cle,conf in (('volets_TO','TO'),('remise_gaz','LDG')):
    t=TAB['taux_montee'][cle]; l=[]
    for mm in t['masses']:
        for p in mm['isa']['0']:
            k0=interp(mm['vitesse_kias'],CAL[conf]); h=p['alt_ft']; V,M,q,rho=cas2(k0,h)
            fac=1+V/G*(cas2(k0,h+500)[0]-cas2(k0,max(0,h-500))[0])/((h+500-max(0,h-500))*FT)
            D=T_(P100,V,h)-W(mm['masse_lb'])*p['ft_min']*FT/60*fac/V; cl=W(mm['masse_lb'])/(q*S); l.append(D/(q*S)-CD0-K*cl*cl)
    inc[cle]=float(np.mean(l)); print(cle,'dCD0 = %.4f +/- %.4f'%(inc[cle],np.std(l)))
R_['dCD']={k_:round(v,4) for k_,v in inc.items()}; DTO,DLG=inc['volets_TO'],inc['remise_gaz']
# ---------- 4. TRQ en palier et en finale
def trq(m,kias,h,conf='UP',dcd=0.0,gam=0.0,disa=0.0):
    V,M,q,rho=cas2(interp(kias,CAL[conf]),h,disa); cl=W(m)*math.cos(math.radians(gam))/(q*S); D=q*S*(CD0+dcd+K*cl*cl)+W(m)*math.sin(math.radians(gam))
    lo,hi=0.0,2.0
    for _ in range(50):
        x=(lo+hi)/2
        if T_(x*P100,V,h,disa)>D: hi=x
        else: lo=x
    return 100*x,cl
print('--- TRQ'); R_['trq_calcule']=[]
for nom,m,k0,h,conf,dcd,g in [('palier lisse',6579,120,1000,'UP',0,0),('palier lisse',6579,150,1000,'UP',0,0),('palier lisse',6579,170,1000,'UP',0,0),('palier lisse',6579,200,1000,'UP',0,0),
    ('vent arriere train+TO',6579,120,1000,'TO',DTO+.02,0),('palier TO train rentre',6579,110,1000,'TO',DTO,0),('palier LDG train',6579,90,1000,'LDG',DLG,0),('finale 3 deg LDG',5512,85,500,'LDG',DLG,-3),('finale 3 deg LDG',6579,85,500,'LDG',DLG,-3),('finale 3 deg LDG',7110,85,500,'LDG',DLG,-3),('palier lisse',7100,182,0,'UP',0,0),('palier lisse',6300,176,0,'UP',0,0),('palier lisse',5500,172,0,'UP',0,0),('palier lisse',6300,152,28000,'UP',0,0),('palier lisse',7100,213,10000,'UP',0,0)]:
    x,cl=trq(m,k0,h,conf,dcd,g); R_['trq_calcule'].append({'cas':nom,'masse_lb':m,'kias':k0,'alt_ft':h,'trq_pct':round(x),'CL':round(cl,2)}); print(nom,m,'lb',k0,'KIAS',h,'ft : TRQ %.0f %% CL %.2f'%(x,cl))
# ---------- 5. vitesse max en palier au niveau mer, contrôle sur p505
for h,tr in ((0,100),(10000,100),(20000,100),(28000,98),(31000,87)):
    for m in (5500,7100):
        lo,hi=150,300
        for _ in range(40):
            x=(lo+hi)/2
            if trq(m,x,h)[0]>tr: hi=x
            else: lo=x
        print('VMAX',h,m,'%.0f KIAS'%x,end=' ; ')
print()
# ---------- 6. plané
R_['plane']=[]
for h in (0,2000,5000,10000,15000,20000,25000,30000):
    V=cas2(interp(120,CAL['UP']),h)[0]; vz=V*math.sin(math.atan(1/13.7)); R_['plane'].append({'alt_ft':h,'ktas':round(V/KT),'ft_min':int(round(vz/FT*60,-1))})
print(R_['plane'])
for m in (5512,6579,7394):
    q=cas2(interp(120,CAL['UP']),0)[2]; cl=W(m)/(q*S); print(m,'lb CL plané',round(cl,3),'dCD0 hélice en drapeau pour 13,7 :',round(cl/13.7-(CD0+K*cl*cl),4))
# ---------- 7. décollage : accélération moyenne tirée des tableaux, et roulage recalculé
print('--- décollage'); R_['decollage']=[]
for m,vr,gr,d50,v50 in ((5512,77,850,1380,91),(6579,85,1260,1820,94),(7394,90,1720,2440,99),(7615,90,1805,2535,99)):
    V=interp(vr,CAL['TO'])*KT; a=V*V/(2*gr*FT); t=2*gr*FT/V
    # intégration : poussée du modèle plafonnée (statique), mu 0.03, CL roulage 0.6
    def roul(Tst,tau):
        v=0;x=0;tt=0;dt=.02
        while v<V:
            q=.5*RHO0*v*v; Tm=min(Tst,T_(P100,max(v,5)))*(1-math.exp(-tt/tau)) if tau else min(Tst,T_(P100,max(v,5)))
            N=max(0,W(m)-q*S*.6); D=q*S*(CD0+DTO+.02+K*.36); v+=(Tm-D-.03*N)/(m*LB)*dt; x+=v*dt; tt+=dt
        return x/FT,tt
    g1,t1=roul(11500,1.0)
    R_['decollage'].append({'masse_lb':m,'vr_kias':vr,'roulage_ft':gr,'acceleration_moyenne_ms2':round(a,2),'duree_s_si_acceleration_constante':round(t,1)}); print(m,'a moy %.2f m/s2 (%.2f g) durée %.1f s ; modèle Tst 11,5 kN tau 1 s : %.0f ft %.1f s'%(a,a/G,t,g1,t1))
# ---------- 8. atterrissage
print('--- atterrissage'); R_['atterrissage']=[]
for m,vtd,gr,d50,vap in ((7110,78,1840,2430,85),(6250,65,1215,2135,80),(5071,60,1030,2135,80)):
    V=interp(vtd,CAL['LDG'])*KT; a=V*V/(2*gr*FT); R_['atterrissage'].append({'masse_lb':m,'toucher_kias':vtd,'roulage_ft':gr,'deceleration_moyenne_ms2':round(a,2),'duree_s':round(V/a,1)}); print(m,'décélération %.2f m/s2 (%.3f g) durée %.0f s'%(a,a/G,V/a))
json.dump(R_,open(os.path.join(ICI,'derive.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1)
