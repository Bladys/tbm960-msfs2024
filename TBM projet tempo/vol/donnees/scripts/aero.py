# Outils communs : atmosphère standard, étalonnage badin (PIM p416), hélice idéale.
import math, json, os
ICI=os.path.dirname(os.path.abspath(__file__))
G=9.80665; R=287.05287; GAM=1.4
FT=0.3048; KT=0.514444; LB=0.45359237
P0=101325.0; T0=288.15; RHO0=1.225; A0=340.294
S=18.00; B=12.833; C=1.510; AR=8.216; L=10.736
D_H=91*0.0254; A_H=math.pi*D_H**2/4
P100=895*745.69987        # W, 100 % TRQ à 1 925 tr/min
N100=1925/60.0
def atm(h_ft,disa=0.0):
    h=h_ft*FT
    if h<=11000: Ts=T0-0.0065*h; p=P0*(Ts/T0)**5.25588
    else:
        Ts=216.65; p=P0*(216.65/T0)**5.25588*math.exp(-G*(h-11000)/(R*216.65))
    T=Ts+disa; rho=p/(R*T); a=math.sqrt(GAM*R*T)
    return T,p,rho,a
# PIM p416 : KIAS -> KCAS (moteur en marche, atterrisseur/volets)
CAL={'UP':[(125,128),(150,154),(175,179),(200,205),(225,230),(250,255),(266,271)],
     'TO':[(70,69),(80,80),(90,90),(100,101),(120,121),(140,141),(160,162)],
     'LDG':[(60,58),(70,68),(80,78),(90,88),(100,98),(110,108),(120,118)]}
def interp(x,t):
    if x<=t[0][0]: a,b=t[0],t[1]
    elif x>=t[-1][0]: a,b=t[-2],t[-1]
    else:
        for a,b in zip(t,t[1:]):
            if a[0]<=x<=b[0]: break
    return a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0])
def kcas(kias,conf='UP'): return interp(kias,CAL[conf])
def cas2(kc,h_ft,disa=0.0):
    """KCAS -> (TAS m/s, Mach, q Pa, rho)"""
    T,p,rho,a=atm(h_ft,disa)
    qc=P0*((1+0.2*(kc*KT/A0)**2)**3.5-1)
    M=math.sqrt(5*((qc/p+1)**(1/3.5)-1))
    return M*a,M,0.7*p*M*M,rho
def eta_ideale(P,V,rho):
    """rendement de Froude pour la puissance utile P (W) fournie à V"""
    # T(V+vi)=P ; T=2 rho A (V+vi) vi
    lo,hi=0.0,200.0
    for _ in range(80):
        v=(lo+hi)/2
        if 2*rho*A_H*(V+v)**2*v>P: hi=v
        else: lo=v
    return V/(V+v) if V>0 else 0.0, 2*rho*A_H*(V+v)*v
def m_bout(V,a,n=N100): return math.sqrt(V*V+(math.pi*D_H*n)**2)/a
TAB=json.load(open(os.path.join(ICI,'tables_pim.json'),encoding='utf8'))
