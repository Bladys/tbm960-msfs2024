from camgen import *
from cam641 import side
q=lambda a,b:(a/3,b/3)
P=[('W1',q(549,951),(5.175,.655,.60)),('W2',q(585,933),(5.785,.655,.60)),('pb c av',q(421,987),(3.57,0,.49)),('pb c ar',q(458,945),(4.24,0,.89)),('pb G ext av',q(470,1010),(3.79,.60,.42)),('pb G ext ar',q(494,965),(4.37,.47,.86)),
('vitre bas av',q(484,1008),(4.08,.655,.42)),('vitre bas ar',q(525,980),(4.79,.655,.52)),('vitre haut ar',q(524,955),(4.79,.56,.82)),('debut arete',q(643,840),(7.29,0,.99)),('saumon',q(875,596),(11.16,0,2.866)),('bout cone',q(878,733),(11.32,0,.85))]
M,s,r=fit_sim(P); print('\nechelle',round(s,3)); show(P,r)
M2,r2=fit_aff(P); show(P,r2)
for nm,MM in (('sim',M),('aff',M2)):
    for n,uv in [('ICE LIGHT',q(501,1021)),('hublot 3',q(621,914)),('capot av haut',q(268,1078)),('emplanture BA',q(491,1048))]:
        x,z,y=side(MM,uv); print(nm,n,'arm %.2f z %+.2f y %.2f'%(x,z,y))
