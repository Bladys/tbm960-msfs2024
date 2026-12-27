# -*- coding: utf-8 -*-
import sys
t = open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/trous.py", encoding="utf-8").read().split("VUES = {")[0]; sys.argv = ["x"]; exec(t)
from PIL import Image
d = ES.ICI + "../travail/images/"; C = [((0, 24.5, -138), (18.4, 18.6, -113.3), 6), ((0, 24.5, -138), (-18.4, 18.6, -113.3), 6), ((6, 25.2, -134), (-17.6, 18.8, -113.3), 5), ((-11.4, 25.2, -135), (17.4, 18.8, -113.3), 5)]; I_ = []
for k, (o, c, a) in enumerate(C): f = d + "coin_%d.jpg" % k; ES.rend2(L, o, c, a, f, taille=(800, 500), sur=1, dos=False); I_.append(Image.open(f))
W = Image.new("RGB", (1606, 1006)); [W.paste(i, (803 * (k % 2), 503 * (k // 2))) for k, i in enumerate(I_)]; W.save(d + "coins.jpg", quality=92)
