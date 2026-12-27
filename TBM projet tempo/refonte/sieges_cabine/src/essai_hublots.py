# -*- coding: utf-8 -*-
"""Meme essai, mais avec un decor de cabine : parois sombres et hublots clairs (comme autour de la cible). Dit si le dessus du coussin manque de grain ou si c'etait mon ciel trop uni."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
import lumiere
from essai_densite import *
def env2(d, flou=.35):
    az = np.degrees(np.arctan2(d[..., 0], d[..., 2])); el = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1))); so = 4 + 42 * flou; f = lambda v, h: 1 / (1 + np.exp((np.abs(v) - h) / (so / 3)))
    w = f((az + 200) % 62 - 31, 17) * f(el - 20, 15); return (np.array((.10, .10, .11)) + .10 * np.clip(d[..., 1:2], 0, 1) + w[..., None] * np.array((1.5, 1.8, 2.3)))
lumiere.env = env2
for nom, z in (("creux 0,29 mm", ".24"), ("creux 0,40 mm", ".38")):
    import subprocess; subprocess.run([sys.executable, "-X", "utf8", "-B", MOI + "src/cuir_detail4.py", z], check=True, stdout=subprocess.DEVNULL)
    for t, f in ((noir, "noir"), (None, "beige")):
        for q, d in ((("sans", None),) if z == ".24" else ()) + (("avec", tuile("detail_cuir4", 128., 2)),): im, _, _ = rend(SD, K, 1247, 871, None, x2=2, teinte=t, force=.12, detail=d); im.save(O + "tmp_hub_%s_%s_%s.png" % (f, q, z[1:])); print(nom, f, q, {k: float(round(contraste(im, z_), 1)) for k, z_ in Z.items()})
