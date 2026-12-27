import sys; sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils')
from roue_parker import *
from roue_parker2 import petits
if __name__=='__main__':
    Zn={'disque 159-02700 (30-311)':(828,462,1045,735),'plateau de pression 073-13200':(668,562,872,822),'tube de couple 075-25600':(994,376,1200,634),'corps 091-26000':(318,764,540,1022)}
    for nom,b in Zn.items():
        o=analyse(nom,166,b); o=[q for q in o if q[3]<.25 and q[4]>9 and 6<q[0]<80]; o.sort(key=lambda q:-q[0])
        print('==',nom,len(o)); 
        for q in o[:26]: print('   R %6.2f  u %7.2f  v %7.2f  ecart %.2f  long %.0f'%q)
        us=[q[1] for q in o if q[4]>30]; u0=np.median(us) if us else 0
        s=petits(166,b,u0,Rmin=.6,Rmax=6,arcmin=2.5); s.sort(key=lambda q:-q[0]); print('   petits cercles (u relatif a %.2f)'%u0)
        for r,a,bb,e,t in s[:60]: print('     R %.2f u %.2f v %.2f ecart %.3f tour %.0f'%(r,a,bb,e,t))
