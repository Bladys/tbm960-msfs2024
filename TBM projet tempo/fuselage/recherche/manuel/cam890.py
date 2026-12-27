from camgen import *
q=lambda a,b:(26+a/10,236+b/10)
P=[('debut arete dorsale',q(390,1138),(7.29,0,.99)),('saumon derive AR',q(1408,33),(11.16,0,2.866)),('pied bord de fuite',q(1222,703),(10.53,0,.87)),
('bout cone',q(1415,640),(11.32,0,.85)),('emp G saumon BF',q(1980,935),(10.95,2.49,.85)),('emp G saumon BA',q(1785,1058),(10.24,2.40,.85)),
('emp D saumon BA',q(512,437),(10.30,-2.49,.85)),('emp D saumon BF',q(724,326),(10.95,-2.42,.85))]
M,s,r=fit_sim(P); print('echelle relative',round(s,3),'pt/m',np.round(M[0],2)); show(P,r)
M2,r2=fit_aff(P); print('affine',np.round(M2[:3],2).tolist()); show(P,r2)
for nm,MM in (('sim',M),('aff',M2)):
    print(nm)
    for n,uv in [('ELT ant pied avant',q(402,1075)),('ELT ant pied centre',q(436,1060)),('ELT ant pied arriere',q(470,1045))]:
        x,y,z=on(MM,uv,top); print(f'  {n:24s} arm {x:.2f} lat {y:+.2f} z {z:.2f}')
    for n,uv in [('ELT ant bas fouet',q(445,1015)),('ELT ant bout fouet',q(492,893))]:
        x,z=sym(MM,uv,-.1); print(f'  {n:24s} arm {x:.2f} z {z:.2f} (plan y=-0.1)')
    for n,uv in [('fin boot bas BA',q(808,780)),('fin boot bas BA arriere',q(866,810)),('fin boot haut BA',q(1146,226)),('fin boot haut arriere',q(1168,238)),
                 ('charniere direction bas',q(1018,852)),('charniere direction haut',q(1310,150)),('corne avant bas',q(1210,202)),('corne avant haut',q(1242,130)),('corne haut BA derive',q(1244,106)),
                 ('tab direction bas avant',q(1155,760)),('tab haut avant',q(1247,470)),('tab haut BF',q(1285,450)),('coude BA',q(775,835)),('BF bas',q(1222,703)),('sommet AR',q(1408,33))]:
        x,z=sym(MM,uv,0); print(f'  {n:24s} arm {x:.2f} z {z:.2f}')
    for n,uv in [('G BA root',q(1150,856)),('G boot root',q(1168,824)),('G boot saumon',q(1783,1034)),('G charniere root',q(1306,713)),('G charniere bout',q(1841,945)),('G corne coin',q(1753,1012)),('G corne BA',q(1800,1028)),
                 ('G tab int AV',q(1449,709)),('G tab int BF',q(1485,686)),('G tab ext AV',q(1785,850)),('G tab ext BF',q(1798,840)),('G BF root',q(1428,655)),('G saumon BF',q(1980,935)),
                 ('D tab ext AV',q(873,415)),('D tab ext BF',q(886,405)),('D charniere bout',q(683,390)),('D corne coin',q(587,438))]:
        x,y=flat(MM,uv,.85); print(f'  {n:24s} arm {x:.2f} lat {y:+.2f}')
