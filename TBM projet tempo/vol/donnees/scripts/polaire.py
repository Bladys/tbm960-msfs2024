# Identification [E] de la polaire lisse et du rendement d'hélice.
# Données : croisière maximale MXCR (ISA-10, ISA, ISA+10, séparateur OFF, P2.5) et taux de montée 100 % TRQ à 124 et 170 KIAS.
# Les tableaux RCR et LRCR ne servent PAS à l'ajustement : à couple égal ils donnent une vitesse plus grande quand la masse augmente.
import numpy as np, json, math, sys
from scipy.optimize import least_squares
from aero import *
VT=math.pi*D_H*N100
def points(regimes=('MXCR',),isas=(-10,0,10),montees=True):
    pts=[]
    for t in TAB['croisiere']:
        if t['separateur']!='OFF' or t['air']!='P2.5' or t['isa'] not in isas or t['regime'] not in regimes: continue
        for p in t['points']:
            for m in (5500,6300,7100,7300):
                i=p.get(f'ias_{m}')
                if i is None: continue
                # la TAS imprimée est au noeud ; on la prend telle quelle, M et q en découlent
                T,pr,rho,a=atm(p['alt_ft'],t['isa']); V=p[f'tas_{m}']*KT; M=V/a
                pts.append(dict(src=t['regime'],page=t['page'],isa=t['isa'],h=p['alt_ft'],m=m,ias=i,V=V,M=M,q=0.5*rho*V*V,rho=rho,a=a,P=p['trq']/100*P100,trq=p['trq'],roc=0.0,fac=1.0))
    if montees:
        for cle in ('v124','v170'):
            t=TAB['taux_montee'][cle]
            for mm in t['masses']:
                for p in mm['isa']['0']:
                    k=interp(mm['vitesse_kias'],CAL['UP']); h=p['alt_ft']
                    V,M,q,rho=cas2(k,h); a=atm(h)[3]
                    h1=max(0,h-500); V2=cas2(k,h+500)[0]; V1=cas2(k,h1)[0]
                    fac=1+V/G*(V2-V1)/((h+500-h1)*FT)
                    pts.append(dict(src=cle,page=t['page'],isa=0,h=h,m=mm['masse_lb'],ias=mm['vitesse_kias'],V=V,M=M,q=q,rho=rho,a=a,P=P100,trq=100,roc=p['ft_min']*FT/60,fac=fac))
    return pts
def profil(V,rho,scd):
    lam=np.asarray(V)/VT; x=(np.arange(40)+.5)/40
    I=np.mean((x[:,None]**2+lam[None,:]**2)**1.5,axis=0) if lam.ndim else np.mean((x**2+lam**2)**1.5)
    return 0.5*rho*A_H*VT**3*scd*I
def utile(P,V,rho,kap,scd):
    """puissance utile (W) : P arbre -> pertes de profil -> rendement de Froude"""
    P=np.atleast_1d(np.asarray(P,float)); V=np.atleast_1d(np.asarray(V,float)); rho=np.atleast_1d(np.asarray(rho,float))
    Pd=np.maximum(kap*P-profil(V,rho,scd),1.0)      # puissance donnée au tube de courant = T (V+vi)
    lo=np.zeros_like(Pd); hi=np.full_like(Pd,200.)
    for _ in range(60):
        v=(lo+hi)/2; up=2*rho*A_H*(V+v)**2*v>Pd
        hi=np.where(up,v,hi); lo=np.where(up,lo,v)
    T=2*rho*A_H*(V+v)*v
    return T*V,T
def tab(pts): return {k:np.array([p[k] for p in pts],float) for k in ('h','m','V','M','q','rho','a','P','roc','fac','trq')}
def necess(X,cd0,k,dcm=0.0):
    W=X['m']*LB*G; CL=W/(X['q']*S)
    return X['q']*S*(cd0+dcm*np.maximum(0,X['M']-.45)**2+k*CL**2)*X['V']+W*X['roc']*X['fac'],CL
if __name__=='__main__':
    pts=points(); X=tab(pts); print(len(pts),'points')
    for nom,kapfixe in (('kappa libre',None),('kappa 0,97',0.97),('kappa 0,95',0.95),('kappa 1,00',1.0)):
        def res(x):
            kap=x[3] if kapfixe is None else kapfixe
            Pu,_=utile(X['P'],X['V'],X['rho'],kap,x[2]); Pn,_=necess(X,x[0],x[1]); return Pn/Pu-1
        r=least_squares(res,[.024,.048,.003,.97][:4 if kapfixe is None else 3],bounds=([.01,.02,.0,.8][:4 if kapfixe is None else 3],[.05,.09,.03,1.05][:4 if kapfixe is None else 3]))
        x=list(r.x)+([] if kapfixe is None else [kapfixe]); er=res(r.x)
        J=r.jac; cov=np.linalg.pinv(J.T@J)*er.var(); sg=np.sqrt(np.diag(cov))
        Pu,T=utile(X['P'],X['V'],X['rho'],x[3],x[2]); eta=Pu/X['P']; CL=necess(X,x[0],x[1])[1]
        print('%-12s CD0=%.5f k=%.5f e=%.3f scd=%.5f kap=%.3f | std %.2f %% max %.2f %% | sig %s'%(nom,x[0],x[1],1/(math.pi*AR*x[1]),x[2],x[3],100*er.std(),100*abs(er).max(),' '.join('%.5f'%s for s in sg)))
        for s in ('MXCR','v124','v170'):
            i=[n for n,p in enumerate(pts) if p['src']==s]
            print('   ',s,'moy %.2f %% std %.2f max %.2f'%(100*er[i].mean(),100*er[i].std(),100*abs(er[i]).max()),'eta %.3f-%.3f'%(eta[i].min(),eta[i].max()),'CL %.2f-%.2f'%(CL[i].min(),CL[i].max()))
        for m in (5512,6579,7394):
            V=120; k=interp(120,CAL['UP']) ; q=.5*RHO0*(k*KT)**2; cl=m*LB*G/(q*S); cd=x[0]+x[1]*cl*cl
            print('    plané 120 KIAS %d lb : CL %.3f finesse lisse %.1f ; dCD pour 13,7 : %.4f'%(m,cl,cl/cd,cl/13.7-cd))
        print('    finesse max %.1f à CL %.2f'%(1/(2*math.sqrt(x[0]*x[1])),math.sqrt(x[0]/x[1])))
