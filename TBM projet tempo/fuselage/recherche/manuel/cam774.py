from camgen import *
q=lambda a,b:(26+a*.102,92+b*.102)
P=[('debut arete',q(1122,610),(7.29,0,.99)),('saumon AR',q(1644,60),(11.16,0,2.866)),('pied BF',q(1542,405),(10.53,0,.87)),('feu de queue',q(1640,368),(11.32,0,.85)),
('emp G BF',q(1930,522),(10.95,2.49,.85)),('emp G BA',q(1825,582),(10.24,2.40,.85)),('emp D BA',q(1189,254),(10.30,-2.49,.85)),('emp D BF',q(1298,202),(10.95,-2.42,.85)),
('hublot G1',q(912,858),(5.175,.66,.60)),('hublot G2',q(993,817),(5.785,.66,.60)),
('pb centre av',q(622,936),(3.57,0,.49)),('pb G ext av',q(722,991),(3.79,.60,.42)),('pb G ext ar',q(790,882),(4.37,.47,.86)),('pb centre ar',q(710,845),(4.24,0,.89)),
('vitre bas av',q(764,992),(4.08,.655,.42)),('vitre bas ar',q(863,917),(4.79,.655,.52)),('vitre haut ar',q(853,864),(4.79,.56,.82)),('pointe',q(228,1215),(.58,0,0))]
M,s,r=fit_sim(P); print('echelle',round(s,3)); show(P,r)
M2,r2=fit_aff(P); show(P,r2)
import numpy as np
def side(MM,uv,y):
    A=np.array([[MM[0,0],MM[2,0]],[MM[0,1],MM[2,1]]]); return np.linalg.solve(A,np.array(uv)-MM[3]-MM[1]*y)
for nm,MM in (('sim',M),('aff',M2)):
    for n,uv in [('ICE centre',q(801,1022)),('ICE av bas',q(789,1030)),('ICE ar haut',q(814,1014))]:
        print(nm,n,'arm,z =',np.round(side(MM,uv,.655),2))
    for n,uv in [('phare train avant',q(543,1171))]:
        print(nm,n,'arm,z =',np.round(side(MM,uv,0),2))
    for n,uv in [('hublot 3 dessine',q(1075,775)),('raccord aile haut',q(1027,928)),('raccord aile bord fuite',q(1060,976))]:
        print(nm,n,'arm,z =',np.round(side(MM,uv,.66),2))
