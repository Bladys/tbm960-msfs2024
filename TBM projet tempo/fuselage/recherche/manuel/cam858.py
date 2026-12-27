from camgen import *
P=[('pare-brise centre avant',(64.2,329.8),(3.57,0.0,0.49)),
('pare-brise G coin ext avant',(83.5,339.0),(3.79,0.60,0.42)),
('pare-brise G coin ext arriere',(95.3,317.7),(4.37,0.47,0.86)),
('pare-brise centre arriere',(79.6,310.8),(4.24,0.0,0.89)),
('vitre poste coin bas avant',(91.1,338.4),(4.08,0.655,0.42)),
('vitre poste coin bas arriere',(109.8,324.0),(4.79,0.655,0.52)),
('vitre poste coin haut arriere',(108.0,314.0),(4.79,0.56,0.82)),
('hublot G1',(118.65,311.9),(5.175,0.66,0.60)),
('hublot G2',(133.9,303.3),(5.785,0.66,0.60)),
]
M,s,r=fit_sim(P); print('echelle relative',round(s,3),'pt/m',np.round(M[0],2)); show(P,r)
M2,r2=fit_aff(P); print('affine',np.round(M2[:3],2).tolist()); show(P,r2)
for nm,MM in (('sim',M),('aff',M2)):
    print(nm)
    for n,uv in [('GPS droit centre',(104.3,291.9)),('GPS droit coin av',(101.0,292.3)),('GPS droit coin ar',(107.6,291.6)),('GPS droit coin ext(droite)',(104.9,290.0)),('GPS droit coin int',(103.7,293.8)),
                 ('GPS gauche centre',(108.3,294.3)),('GPS gauche av',(105.0,294.6)),('GPS gauche int',(108.8,292.4)),('GPS gauche ar',(111.5,293.9)),('GPS gauche ext',(107.7,296.2)),
                 ('Iridium centre',(142.8,275.6)),('Iridium g',(140.2,275.6)),('Iridium d',(145.4,275.6))]:
        x,y,z=on(MM,uv,top); print(f'  {n:26s} arm {x:.2f} lat {y:+.2f} z {z:.2f}')
    for n,uv in [('XPDR ventral centre haut',(62.6,351.2)),('XPDR ventral centre',(62.5,352.7))]:
        x,y,z=on(MM,uv,bot); print(f'  {n:26s} arm {x:.2f} lat {y:+.2f} z {z:.2f}')
    for n,uv in [('cadre avant bas milieu',(66.4,358.9)),('cadre arriere bas milieu',(69.6,353.7))]:
        x,z=sym(MM,uv,0); print(f'  {n:26s} arm {x:.2f} z {z:.2f}')
