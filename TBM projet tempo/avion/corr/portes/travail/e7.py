from rempl import rempl
rempl("pieces_fus_porte_cabine.py", [
 ('for t in np.linspace(math.asin((c - L_FIXE / 2) / rb), math.asin((c + L_FIXE / 2) / rb), 4)]; f = f + extrusion(q + [(-u, v) for u, v in q[::-1]], zr + .048, zr + .090, fin="peinture_blanche")      # chaque bande va jusqu\'au tube\n',
  'for t in np.linspace(math.asin(-.98 if c < 0 else (c - L_FIXE / 2) / rb), math.asin(.98 if c > 0 else (c + L_FIXE / 2) / rb), 4)]; f = f + extrusion(q + [(-u, v) for u, v in q[::-1]], zr + .048, zr + .090, fin="peinture_blanche")      # chaque bande va jusqu\'au tube : disque plein jusqu\'au bord du trou [M] N330KT, F-HAHF\n'),
])
rempl("pieces_fus_porte_pilote.py", [
 ('    l, e = .078, .019; v = extrusion(', '    l, e = .064, .015; v = extrusion('),
])
