# Second ajustement [E] : ajoute l'attente (couple déduit du débit) et une traînée de profil d'hélice qui croît avec le Mach de bout de pale
import numpy as np, json, math
from scipy.optimize import least_squares
from aero import *
from polaire import points,tab,VT
def debit_droite(h):
    """débit USG/h = a + b.TRQ, ISA, séparateur OFF, P2.5 : interpolé entre LRCR et MXCR"""
    d={}
    for t in TAB['croisiere']:
        if t['isa']==0 and t['separateur']=='OFF' and t['air']=='P2.5':
            for p in t['points']: d.setdefault(p['alt_ft'],{})[t['regime']]=(p['trq'],p['usg_h'])
    hs=sorted(d); ab=[]
    for x in hs:
        (t1,f1),(t3,f3)=d[x]['LRCR'],d[x]['MXCR']; b=(f3-f1)/(t3-t1); ab.append((f1-b*t1,b))
    return float(np.interp(h,hs,[a for a,_ in ab])),float(np.interp(h,hs,[b for _,b in ab]))
def pts_attente():
    out=[]
    for p in TAB['attente']['points']:
        h=p['alt_ft']; a_,b_=debit_droite(h)
        for m in (5500,6300):
            ff=p[f'm{m}']['usg_30min']*2; tr=(ff-a_)/b_
            V,M,q,rho=cas2(interp(120,CAL['UP']),h); out.append(dict(src='attente',page=564,isa=0,h=h,m=m,ias=120,V=V,M=M,q=q,rho=rho,a=atm(h)[3],P=tr/100*P100,trq=tr,roc=0.0,fac=1.0))
    return out
x_=(np.arange(40)+.5)/40
def scd_eff(V,a,s0,s1): return s0+s1*np.maximum(0,np.sqrt(V*V+VT*VT)/a-0.72)
def profil2(V,rho,a,s0,s1):
    lam=V/VT; I=np.mean((x_[:,None]**2+lam[None,:]**2)**1.5,axis=0); return .5*rho*A_H*VT**3*scd_eff(V,a,s0,s1)*I
def utile2(P,V,rho,a,kap,s0,s1):
    P,V,rho,a=[np.atleast_1d(np.asarray(z,float)) for z in (P,V,rho,a)]
    Pd=np.maximum(kap*P-profil2(V,rho,a,s0,s1),1.0); lo=np.zeros_like(Pd); hi=np.full_like(Pd,200.)
    for _ in range(60):
        v=(lo+hi)/2; up=2*rho*A_H*(V+v)**2*v>Pd; hi=np.where(up,v,hi); lo=np.where(up,lo,v)
    T=2*rho*A_H*(V+v)*v; return T*V,T
if __name__=='__main__':
    p1=points(); p2=pts_attente(); pts=p1+p2; X=tab(pts); w=np.array([1.0 if p['src']=='MXCR' else (1.5 if p['src']!='attente' else 2.0) for p in pts])
    for p in p2: print('attente',int(p['h']),p['m'],'TRQ déduit %.1f'%p['trq'])
    CL=X['m']*LB*G/(X['q']*S); Wt=X['m']*LB*G
    for k in (0.044,0.048,0.052):
      for kap in (None,):
        def f(z):
            Pu,_=utile2(X['P'],X['V'],X['rho'],X['a'],z[3],z[1],z[2]); Pn=X['q']*S*(z[0]+k*CL**2)*X['V']+Wt*X['roc']*X['fac']; return Pn/Pu-1
        r=least_squares(lambda z:w*f(z),[.0235,.002,.01,.95],bounds=([.015,.0005,0,.8],[.04,.02,.1,1.0])); er=f(r.x); z=r.x
        print('k=%.3f e=%.2f CD0=%.5f s0=%.5f s1=%.4f kap=%.3f std %.2f%% max %.2f%%'%(k,1/(math.pi*AR*k),*z,100*er.std(),100*abs(er).max()))
        Pu,T=utile2(X['P'],X['V'],X['rho'],X['a'],z[3],z[1],z[2]); eta=Pu/X['P']
        for s in ('MXCR','v124','v170','attente'):
            i=[n for n,p in enumerate(pts) if p['src']==s]; print('    %-8s moy %5.2f%% std %.2f max %.2f  eta %.3f-%.3f'%(s,100*er[i].mean(),100*er[i].std(),100*abs(er[i]).max(),eta[i].min(),eta[i].max()))
        for m in (5512,6579,7394):
            V,M,q,rho=cas2(interp(120,CAL['UP']),0); cl=m*LB*G/(q*S); print('    plané %d lb CL %.3f L/D lisse %.1f ; écart CD pour 13,7 : %.4f'%(m,cl,cl/(z[0]+k*cl*cl),cl/13.7-(z[0]+k*cl*cl)))
        if k==0.048: json.dump({'CD0':z[0],'K':k,'S0':z[1],'S1':z[2],'KAP':z[3]},open(os.path.join(ICI,'param.json'),'w'))
