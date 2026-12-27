# -*- coding: utf-8 -*-
"""Le dessus du bourrelet : le faible contraste vient-il de la tuile ou de mon eclairage ? Meme tuile (4, reduite 4 fois), lumiere de plus en plus forte et rasante. La cible est eclairee par le soleil."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from essai_filtre import *
A, C = (reduit(np.asarray(Image.open(O + "detail_cuir4_%s.png" % q)), 2) for q in ("NORM", "COMP")); UVS = 4096 / 3.75 / 128
for t, f in ((noir, "noir"), (None, "beige")):
    for cle, force in (((.75, .6, .45), .25 if t else .6), ((.75, .6, .45), 1.5), ((.9, .35, -.5), 1.5), ((-.35, .6, .8), 2.0)):
        r = []
        for e in (0, 1.):
            im, _, _ = rend(S, K, 1247, 871, None, x2=2, teinte=t, force=force, cle=cle, detail=(lambda s: dict(norm=A, comp=C, uvscale=UVS, scale=e, masque=cuir)) if e else None); r.append({k: float(round(contraste(im, z), 1)) for k, z in Z.items()})
        im.save(O + "tmp_soleil_%s_%.1f_%.1f.png" % (f, cle[1], force)); print(f, cle, force, "sans", r[0], "avec", r[1])
