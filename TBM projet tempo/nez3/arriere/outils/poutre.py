import sys
A_ = open('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils/apercu.py', encoding='utf-8').read(); exec(compile(A_[:A_.index('import finitions as FI')], 'faux', 'exec'))
import numpy as np, pieces_alentour as P, finitions as FI
p = P.longeron(); v = p.v; s = -3.85 - v[:, 2]; print('poutre x', v[:, 0].min().round(2), v[:, 0].max().round(2), 's', s.min().round(1), s.max().round(1))
for a, b in ((12.5, 14.2), (14.2, 14.6), (14.6, 15.0), (15.0, 15.4), (15.4, 16.5)):
    k = (v[:, 1] > a) & (v[:, 1] <= b) & (s > 50) & (v[:, 0] > 0); print('y %.1f-%.1f' % (a, b), 'x', (v[k, 0].min().round(3), v[k, 0].max().round(3)) if k.any() else '-', len(v[k]))
f = [(sum(1 for _ in q), i) for i, q in enumerate(p.f)]
for i, q in enumerate(p.f):
    w = p.v[list(q)]
    if abs(w[:, 0].max() - w[:, 0].min()) < .3 and w[:, 0].min() > 1 and w[:, 1].min() < 14.6 and w[:, 1].max() > 14.6 and (-3.85 - w[:, 2]).max() > 60 and (-3.85 - w[:, 2]).min() < 61.5: print('ame', p.m[i], w[:, 0].min().round(3), w[:, 0].max().round(3), 'y', w[:, 1].min().round(2), w[:, 1].max().round(2), 's', (-3.85 - w[:, 2]).min().round(1), (-3.85 - w[:, 2]).max().round(1)); break
for n, c in FI.F.items():
    r, g, b = c[0]
    if .15 < r < .75 and .5 < g / r < .85 and .2 < b / r < .62: print(n, c[:3])
