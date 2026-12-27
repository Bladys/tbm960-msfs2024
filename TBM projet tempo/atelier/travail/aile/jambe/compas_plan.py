# contours des compas de la photo b ramenes dans le plan de la piece (X = le long de l'axe, s = le long du bras, w = vers l'avant)
import sys, numpy as np
sys.path[:0]=['C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile']
import cotes_aile as G, inv
np.set_printoptions(suppress=True,precision=2,linewidth=180)
BASE=np.array([G.X_JAMBE,G.Y_BAS_FUT,G.A_JAMBE]); H0=G.COMPAS_H0-BASE; B0=G.COMPAS_B0-BASE; B=B0+np.array([0,6.5*.64,0]); S=G._coude(H0,B,G.L_COMPAS,(0,0,1)); n_=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def plan(A,p,w0):
    s=n_(S-A); w=np.cross([1.0,0,0],s); w=w if w[2]>0 else -w; o,v=inv.rayon('b',p); o=o[[0,2,1]]; v=v[[0,2,1]]; k=((A+w*w0-o)@w)/(v@w); Q=o+k*v; return Q[0],float((Q-A)@s)
if __name__=='__main__':
    H=dict([('haut, bras exterieur, bord ext',[(937,362),(941,370),(945,378),(948,385),(950,390),(948.5,400),(950,410),(953,420),(956,427)]),
     ('haut, bras exterieur, bord int',[(942,397),(941,405),(942,415),(943,424)]),
     ('haut, bras interieur, bord ext (bas)',[(872,395),(880,399),(890,402.5),(900,406),(910,411.5),(918,417),(924,424),(929,430)]),
     ('haut, bras interieur, arete int',[(868,372),(880,382),(895,387),(905,391),(915,396),(921,400),(930,409),(936,418)]),
     ('haut, levre haut',[(875,370),(890,372.5),(905,373),(920,370),(930,366)]),('haut, levre bas',[(880,382),(900,383),(915,380),(930,378)]),
     ('vis laiton',[(930.5,397)]),('anneau, jonction',[(950,390),(960,399)])])
    for k,L in H.items():
        for w0 in (.30,0,-.30): print(k,'w %+.2f'%w0,' '.join('(%.2f %.2f)'%plan(H0,p,w0) for p in L))
    L_=dict([('bas, bras interieur, bord sup',[(858,480),(870,472),(888,461),(900,453.5),(910,447.5),(918,443)]),('bas, bras interieur, bord inf',[(880,484),(895,478),(905,472),(912,466),(920,459),(928,456)]),
     ('bas, bras exterieur, bord ext',[(938,489),(932,481),(926,474),(922,469)]),('bas, bras exterieur, bord droit',[(941,489),(940,480),(935,472),(926,465)]),('bas, levre',[(868,497),(880,490),(895,486),(910,484),(925,487)])])
    for k,L in L_.items():
        for w0 in (.30,0,-.30): print(k,'w %+.2f'%w0,' '.join('(%.2f %.2f)'%plan(B,p,w0) for p in L))
