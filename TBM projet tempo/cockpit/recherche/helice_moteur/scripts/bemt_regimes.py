# Calage estime [E] pour les regimes releves. Couple = TRQ x 3311 N.m ; vitesses TAS ; densites ISA.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bemt import *
def isa(ft):
    h=ft*0.3048; T=288.15-0.0065*h if h<11000 else 216.65; p=101325*(T/288.15)**5.2559 if h<11000 else 22632*np.exp(-(h-11000)/6341.6)
    return p/(287.05*T)
def tas(kias,ft): return kias*0.514444*np.sqrt(1.225/isa(ft))
cas=[('ralenti sol',3,1117,0,0),('roulage bas',3,1245,8*0.514,0),('roulage',5,1500,12*0.514,0),
('sur freins 45 %',45,1935,0,0),('plein gaz arret',100,1925,0,0),('decollage 60 kt',100,1925,60*0.514,0),('rotation 90 kt',100,1925,90*0.514,0),
('montee 124 KIAS 0 ft',100,1925,tas(124,0),0),('montee 124 KIAS FL200',100,1925,tas(124,20000),20000),('montee 170 KIAS FL100',100,1925,tas(170,10000),10000),
('croisiere FL280 ~210 KIAS 98 %',98,1925,tas(210,28000),28000),('croisiere FL310 ~195 KIAS 85 %',85,1925,tas(195,31000),31000),('5000 ft 180 KIAS 41 %',41,1925,tas(180,5000),5000),
('approche 85 KIAS 24 %',24,1925,tas(85,500),500),('approche 85 KIAS 16 %',16,1925,tas(85,500),500),('arrondi ralenti vol',5,1465,75*0.514,0),('juste apres toucher',2,1240,65*0.514,0),
('descente ralenti 200 KIAS',0,1925,tas(200,10000),10000)]
print('%-34s %5s %6s %7s %6s  %s' % ('cas','TRQ','Np','V m/s','rho','beta 30 in possibles (deg)'))
for nom,q,n,V,alt in cas:
    s,qmin,qmax=beta_pour(q/100*3311.,n,V,isa(alt),-9.3,60,70)
    print('%-34s %5.0f %6.0f %7.1f %6.3f  %s   (Q min %.1f %%)' % (nom,q,n,V,isa(alt),' ; '.join('%.1f'%b for b in s) or 'aucun', 100*qmin/3311))
print('Inversion, beta -9.3 :')
for n in (1500,1700,1900):
    for V in (0,20,35):
        Q,T=perf(-9.3,n,V,1.225); print('  Np %d V %d m/s : couple %.0f %%  poussee %.0f N' % (n,V,100*Q/3311,T))
