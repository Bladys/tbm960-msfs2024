from camgen import *
q=lambda a,b:(215+a/10,193+b/10)
P=[('saumon AR',q(770,53),(11.16,0,2.866)),('pied BF',q(617,567),(10.53,0,.87)),('bout cone',q(778,508),(11.32,0,.85)),
('emp G BF',q(1195,740),(10.95,2.49,.85)),('emp G BA',q(1040,830),(10.24,2.40,.85)),('emp D BA',q(97,345),(10.30,-2.49,.85)),('emp D BF',q(254,264),(10.95,-2.42,.85))]
M,s,r=fit_sim(P); print('echelle',round(s,3)); show(P,r)
M2,r2=fit_aff(P); show(P,r2)
for nm,MM in (('sim',M),('aff',M2)):
    for n,uv in [('detecteur centre',q(630,177)),('detecteur haut',q(638,160)),('detecteur bas',q(622,194)),('boot haut BA',q(577,191)),('boot haut AR',q(593,201)),('boot bas BA',q(314,607)),('boot bas AR',q(356,630)),('coin saumon',q(655,103)),('coude',q(273,660))]:
        for y in (0.0,0.06):
            x,z=sym(MM,uv,y); print(f'{nm} {n:20s} y={y:.2f} arm {x:.2f} z {z:+.2f}')
    for n,uv in [('G boot int',q(570,670)),('G boot int AR',q(583,645)),('G boot ext AR',q(1048,813)),('G corne boot int',q(1042,798)),('G corne boot AR int',q(1066,784)),('G corne boot AR ext',q(1110,806)),('G corne boot ext',q(1086,821))]:
        x,y=flat(MM,uv,.85); print(f'{nm} {n:20s} arm {x:.2f} lat {y:+.2f}')
