"""etiq.py : pose des etiquettes de mon lot sur leurs pieces, sans Blender ; carte des hauteurs vues par les rayons"""
import sys
A_ = open('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils/apercu.py', encoding='utf-8').read(); exec(compile(A_[:A_.index('import finitions as FI')], 'faux', 'exec'))
import numpy as np, pieces_alentour as P, decors as D
from formes import repere
for nom, f in (('ALTERNATEUR_SECOURS', P.alternateur_secours), ('COMPRESSEUR_CLIM', P.compresseur_clim), ('DEMARREUR_GENERATEUR', P.demarreur_generateur), ('VANNE_CLOISON', P.vanne_cloison)):
    L = [d for d in D.DECORS if d['sur'] == nom]
    if not L: print(nom, 'pas de decor'); continue
    p = f(); p = p[0] if isinstance(p, tuple) else p; tri = []; qui = []
    for i, q in enumerate(p.f):
        for j in range(1, len(q) - 1): tri.append((q[0], q[j], q[j + 1])); qui.append(i)
    A = p.v[np.array(tri)]; e1, e2 = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]
    for d in L:
        M = repere(d['o'], d['n'], d['x']); z = M[:3, 2]; l, h = d['l'], d['h']; nx, ny = max(2, round(l / .28)), max(2, round(h / .28)); C = []; F = set(); print(d['nom'], 'o', np.round(d['o'], 2))
        for j in range(ny + 1):
            r = []
            for i in range(nx + 1):
                o = (M @ np.array([(i / nx - .5) * (l - .006), (j / ny - .5) * (h - .006), 2.5, 1]))[:3]; k = np.cross(-z, e2); det = (e1 * k).sum(1); ok = np.abs(det) > 1e-12; iv = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - A[:, 0]; u = (s * k).sum(1) * iv; q = np.cross(s, e1); v = (q @ -z) * iv; t = (e2 * q).sum(1) * iv
                b = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-6)
                if not b.any(): r.append('  RATE'); continue
                m = np.argmin(np.where(b, t, 1e9)); r.append('%6.2f' % (2.5 - t[m])); F.add(p.m[qui[m]])
            print('   ', ' '.join(r))
        print('    finitions touchees :', F)
