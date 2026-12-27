# [E] Tableaux de contrôle recalculés avec la polaire et le rendement d'hélice identifiés sur les tableaux du manuel.
import json, math, os
import numpy as np
from aero import *
from polaire2 import utile2, debit_droite
P_=json.load(open(os.path.join(ICI,'param.json'))); CD0,K,S0,S1,KAP=[P_[k] for k in('CD0','K','S0','S1','KAP')]
D_=json.load(open(os.path.join(ICI,'derive.json'),encoding='utf8')); DTO,DLG=D_['dCD']['volets_TO'],D_['dCD']['remise_gaz']
W=lambda lb: lb*LB*G
def T_(P,V,h=0,disa=0):
    T,p,rho,a=atm(h,disa); return float(utile2(P,V,rho,a,KAP,S0,S1)[1][0])
def cd0(conf,train): 
    return CD0+{'UP':0.0,'TO':DTO,'LDG':DLG-TR}[conf]+(TR if train else 0.0)
TR=.035      # atterrisseur sorti : hypothèse centrale (0,020 à 0,055)
def trq(m,kias,h,conf='UP',train=False,vz=0.0,disa=0.0,dcd=0.0):
    V,M,q,rho=cas2(interp(kias,CAL[conf]),h,disa); sg=vz*FT/60/V; cl=W(m)*math.sqrt(1-sg*sg)/(q*S); D=q*S*(cd0(conf,train)+dcd+K*cl*cl)+W(m)*sg
    if D<=0: return 0.0,cl
    lo,hi=0.0,2.5
    for _ in range(50):
        x=(lo+hi)/2
        if T_(x*P100,V,h,disa)>D: hi=x
        else: lo=x
    return 100*x,cl
def roc(m,kias,h,t=100,conf='UP',train=False,disa=0.0):
    k0=interp(kias,CAL[conf]); V,M,q,rho=cas2(k0,h,disa); cl=W(m)/(q*S); D=q*S*(cd0(conf,train)+K*cl*cl)
    h1=max(0,h-500); fac=1+V/G*(cas2(k0,h+500,disa)[0]-cas2(k0,h1,disa)[0])/((h+500-h1)*FT)
    return (T_(t/100*P100,V,h,disa)-D)*V/W(m)/fac/FT*60
if __name__=='__main__':
    R={}
    # 1. palier lisse
    R['palier_lisse']=[]
    for m in (5512,6579,7394):
        for h in (0,1000,5000,10000,20000,28000):
            l=[]
            for k in (100,110,120,130,140,150,160,170,180,190,200,210,220,230,240):
                t,cl=trq(m,k,h)
                if t>104 or (h==28000 and t>98) or cl>1.25: continue
                a_,b_=debit_droite(h); l.append(dict(kias=k,trq_pct=round(t),usg_h=round(a_+b_*t,0),CL=round(cl,2),alpha_deg=round((cl/5.62)*57.3-2.0-1.5,1)))
            R['palier_lisse'].append(dict(masse_lb=m,alt_ft=h,points=l))
    # 2. palier, train et volets
    R['palier_configurations']=[]
    for conf,train,ks in (('TO',False,(100,110,120,140,160)),('TO',True,(100,110,120,140,160)),('LDG',True,(85,90,95,100,110,120)),('UP',True,(120,140,160,178))):
        for m in (5512,6579,7394):
            R['palier_configurations'].append(dict(volets=conf,train='sorti' if train else 'rentré',masse_lb=m,alt_ft=1000,points=[dict(kias=k,trq_pct=round(trq(m,k,1000,conf,train)[0]),
                 fourchette_trq=[round(trq(m,k,1000,conf,train,dcd=d)[0]) for d in ((-.015,.02) if (train and conf!='LDG') else (0,0))]) for k in ks]))
    # 3. finale
    R['finale']=[]
    for m in (5512,6579,7110):
        for pente in (3.0,):
            V=cas2(interp(85,CAL['LDG']),500)[0]; vz=-V*math.sin(math.radians(pente))/FT*60
            R['finale'].append(dict(masse_lb=m,kias=85,pente_deg=pente,vz_ft_min=round(vz,-1),trq_pct=round(trq(m,85,500,'LDG',True,vz)[0])))
    # 4. contrôles : taux de montée et vitesses maximales recalculés contre le manuel
    e=[]
    for cle in ('v124','v170'):
        for mm in TAB['taux_montee'][cle]['masses']:
            for p in mm['isa']['0']: e.append((roc(mm['masse_lb'],mm['vitesse_kias'],p['alt_ft'])-p['ft_min'],p['ft_min']))
    e=np.array(e); R['controle_montee']=dict(points=len(e),ecart_moyen_ft_min=round(float(e[:,0].mean())),ecart_max_ft_min=round(float(abs(e[:,0]).max())),ecart_type_pct=round(float((100*e[:,0]/e[:,1]).std()),1))
    ev=[]
    for t in TAB['croisiere']:
        if (t['regime'],t['isa'],t['separateur'],t['air'])!=('MXCR',0,'OFF','P2.5'): continue
        for p in t['points']:
            for m in (5500,6300,7100,7300):
                lo,hi=120,300
                for _ in range(40):
                    x=(lo+hi)/2
                    if trq(m,x,p['alt_ft'])[0]>p['trq']: hi=x
                    else: lo=x
                ev.append(x-p[f'ias_{m}'])
    ev=np.array(ev); R['controle_vitesse_max']=dict(points=len(ev),ecart_moyen_kias=round(float(ev.mean()),1),ecart_max_kias=round(float(abs(ev).max()),1))
    # 5. anomalie RCR / LRCR : couple recalculé pour chaque masse à la vitesse imprimée
    R['anomalie_RCR_LRCR']=[]
    for t in TAB['croisiere']:
        if t['isa']!=0 or t['separateur']!='OFF' or t['air']!='P2.5' or t['regime']=='MXCR': continue
        for p in t['points']:
            if p['alt_ft'] in (0,5000,10000,20000,28000): R['anomalie_RCR_LRCR'].append(dict(regime=t['regime'],page_pdf=t['page'],alt_ft=p['alt_ft'],trq_imprime=p['trq'],trq_recalcule={str(m):round(trq(m,p[f'ias_{m}'],p['alt_ft'])[0]) for m in (5500,6300,7100,7300)}))
    # 6. variations de trim attendues (sens seulement) : non calculables sans mesure
    json.dump(R,open(os.path.join(ICI,'perf.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1)
    for b in R['palier_lisse']: 
        if b['masse_lb']==6579: print(b['alt_ft'],[(p['kias'],p['trq_pct'],p['usg_h']) for p in b['points']])
    for b in R['palier_configurations']: print(b['volets'],b['train'],b['masse_lb'],[(p['kias'],p['trq_pct'],p['fourchette_trq']) for p in b['points']])
    print(R['finale']); print(R['controle_montee'],R['controle_vitesse_max'])
    for a in R['anomalie_RCR_LRCR']: print(a)
