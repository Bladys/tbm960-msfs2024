"""tri des PID : plus grand retard ajoute supporte (s) a effet x1 et x2, et qualite"""
from rejeu import *
E4=CAS+((266,10000),)
def mr(J,kt):
    for r in (3,5,7,9,11,13,16,20,25):
        for v,z in E4:
            R=vol_l(J,v,z,'cap',60,r=r,kt=kt,besoin=.03)[0]
            if len(R)<60/h-1 or np.ptp(R[-300:,3])>.4*1.5: return r*h
    return 9.
def mp(J,kt):
    for r in (3,5,7,9,11,13,16,20,25):
        for v,z in E4:
            R=vol_t(J,v,z,'montee',30,r=r,kt=kt,dz=5000,I0=-2)[0]
            if len(R)<30/h-1 or np.ptp(R[-300:,3])>.4: return r*h
    return 9.
if sys.argv[1]=='r':
    for p in ((1,.001,1),(1,.1,1),(1.5,.1,1),(1.5,.2,1),(1.5,.3,1),(2,.05,.4),(2,.2,1),(2,.5,1),(3,.5,1)):
        J=dict(r=p,vr=5.,ar=3.); A=[lc(vol_l(J,v,z,'cap',150,besoin=.05,kt=k)[0]) for v,z in CAS for k in (.5,1)]; C=[lr(vol_l(J,v,z,'route',220,besoin=.05,kt=k)[0]) for v,z in CAS for k in (.5,1)]
        print('roll',p,'retard limite x1 %.2f x2 %.2f'%(mr(J,1),mr(J,2)),'| cap depasse %.1f reste %.1f | route pire +%.2f NM reste %.0f ft'%(max(a[1] for a in A),max(a[3] for a in A),max(c[1] for c in C),max(c[2] for c in C)))
else:
    for p in ((1,.01,2),(1,.2,8),(2,.1,10),(2,.1,5),(1.5,.2,4),(1.5,.2,6),(2,.3,5),(2,.5,4),(2,.5,8),(3,.5,8),(8,.18,20),(8,.18,90)):
        J=dict(p=p); A=[mt(vol_t(J,v,z,'montee',110,I0=-2.5,kt=k)[0]) for v,z in CAS for k in (.5,1)]
        print('pitch',p,'retard limite x1 %.2f x2 %.2f'%(mp(J,1),mp(J,2)),'| montee etablie en %.0f a %.0f s, capture +%.0f ft, reste %.0f ft'%(min(a[0] for a in A),max(a[0] for a in A),max(a[1] for a in A),max(a[2] for a in A)))
