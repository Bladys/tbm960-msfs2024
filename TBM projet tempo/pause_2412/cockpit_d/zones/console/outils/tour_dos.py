# -*- coding: utf-8 -*-
"""tour_dos.py [ouvert] : depuis 33 points tout autour (cote cabine), quelles pieces montrent le dos d'une face ? Ecrit la vue la plus fautive dans brouillon/dos_pire.jpg."""
import sys, math, numpy as np, vite
from heurts import lit
P = lit(0); R = {}; pire = (0, None)
if "ouvert" in sys.argv: P.pop("SOL_001"); P.pop("SOL_002")
for cible, d, H, champ in (((0, 1.5, -119.5), 26., (3., 10., 20.), 30.), ((0, 4.6, -120.8), 11., (-1.2, 3., 8.), 30.)):
    for h in H:
        for az in (-105, -80, -50, -25, 0, 25, 50, 80, 105):
            z = min(h, d * .9); r = math.sqrt(d * d - z * z); e = (cible[0] + r * math.sin(math.radians(az)), cible[1] + z, cible[2] - r * math.cos(math.radians(az))); im = vite.vue(P, e, cible, champ, 700, 520, aretes=False, bavard=False); n = (np.array(im) == [255, 0, 0]).all(-1).sum()
            if n > 3: R[(az, h, d)] = (int(n), dict(vite.FIN))
            if n > pire[0]: pire = (n, im.copy(), (az, h, d))
for k, v in sorted(R.items(), key=lambda x: -x[1][0])[:14]: print("azimut %d hauteur %.1f distance %.0f :" % k, v)
print(len(R), "vues avec des dos")
if pire[1]: pire[1].save("../brouillon/dos_pire.jpg"); print("pire", pire[2])
