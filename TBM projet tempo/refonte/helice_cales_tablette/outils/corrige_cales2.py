# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
C = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/atelier/cales/"
remplace(C + "pieces_cales_blocs.py", [
('''p = f.bloc(C, -L / 2, L / 2, ch, "cale_caoutchouc", bas=ch, trous=[h])
''', '''p = f.bloc(C, -L / 2, L / 2, ch, "cale_caoutchouc", bas=ch, trous=[h])
    k = [i for i, q in enumerate(p.f) if max(p.v[j][1] for j in q) > 1e-4]; p.f, p.uv, p.m = [p.f[i] for i in k], [p.uv[i] for i in k], [p.m[i] for i in k]      # la semelle est posee sur le sol : personne ne la voit, et elle prenait un sixieme de la planche
'''),
])
remplace(C + "cotes_cales.py", [
('SECTION = dict(fine=((-60.0, .66), (-32.0, .86), (0.0, 1.025), (32.0, .86)), simple=((-60.0, .68), (-22.0, .965), (22.0, .965)))\n',
 'SECTION = dict(fine=((-60.0, .66), (-40.0, .79), (-14.0, .995), (14.0, .995), (40.0, .79)), simple=((-60.0, .66), (-32.0, .86), (0.0, 1.025), (32.0, .86)))\n'),
('PAS_ANNEAU = dict(fine=.155, simple=PAS_CORDE / 8)', 'PAS_ANNEAU = dict(fine=.148, simple=PAS_CORDE / 8)'),
])
remplace(C + "famille.py", [
('((.046, .045, .043), .45), .0, "caoutchouc vulcanisé noir")', '((.072, .069, .064), .80), .0, "caoutchouc vulcanisé noir")'),
])
