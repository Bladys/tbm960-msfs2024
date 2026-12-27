"""un seul reglage change a la fois ; route a 1 NM, virage de 90 degres"""
from rejeu import *
I=JX['installe']
def rte(J,**k): return ' '.join('%d: %3.0fs +%.2f/%.0fft'%(v,*lr(vol_l(J,v,z,'route',300,**k)[0])) for v,z in CAS)
def cap(J,**k): return ' '.join('%d: %3.0fs +%.1f/%.1f'%(v,B[0],B[1],B[3]) for v,z in CAS for B in [lc(vol_l(J,v,z,'cap',150,**k)[0])])
print('1. vitesse et acceleration de roulis (rollPID installe) : route, puis effet x0,5')
for vr,ar in ((3,1.8),(5,1.8),(3,3),(5,3),(6,4),(10,5)):
    J=dict(I,vr=vr,ar=ar); print(' %4.1f/%.1f '%(vr,ar),rte(J),' | x0,5 ',rte(J,kt=.5))
print('2. amortisseur de lacet : ordre = gain x lacet ; en rad/s puis en deg/s ; virage de 90 puis route')
for nom,y in (('gain 0',0.),('gain 1, rad/s',1.),('gain 0,17 deg/s',9.7),('gain 1, deg/s',57.3)): print(' %-16s'%nom,cap(I,yd=y),' | ',rte(I,yd=y))
print('3. bornes de I : si elles etaient en deg/s (contredit par v6)')
for nom,bp,br in (('radians',None,None),('deg/s 1 et 8',1.,8.),('deg/s 100',100.,100.)):
    print(' %-14s'%nom,' '.join('%d: VS %.0fs +%.0f/%.0f raz %d'%(v,*mt(R)[:3],s.raz) for v,z in CAS for R,s in [vol_t(I,v,z,'montee',130,I0=-2.5,bI=bp,raf=.4)]),'|',cap(I,besoin=.03,bI=br,raf=2.))
print('4. marge : va-et-vient restant du compensateur / de l inclinaison, retard 0,04 0,2 0,4 s, effet x1 et x2')
for n in ('installe','HJet','choix','doux','ferme'):
    J=JX[n]; print(' %-10s'%n,' '.join('%.2fs x%d: %.1f/%.1f'%(r*h,kt,max(np.ptp(vol_t(J,v,z,'montee',70,r=r,kt=kt)[0][-600:,4]) for v,z in CAS),max(np.ptp(vol_l(J,v,z,'cap',130,r=r,kt=kt)[0][-600:,2]) for v,z in CAS)) for r in (2,10,20) for kt in (1,2)))
print('5. compensateur necessaire par degre d incidence, effet d un degre'); 
for v,z in CAS+((266,10000),): La,Ma,Mq,Mt=tangage(v,z); print('  %d kt %d ft : elasticite %.2f, %.2f deg de compensateur par deg d incidence, taux %.2f deg/s par deg'%(v,z,EP(v),-Ma/Mt,Mt*La/(-Ma-Mq*La)))
