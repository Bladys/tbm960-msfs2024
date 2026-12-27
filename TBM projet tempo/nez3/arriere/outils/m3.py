"""Pente des rangs de la gaufre -> relief du flanc x(s)."""
import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils')
from cam import *
from scipy.ndimage import gaussian_filter as G, sobel
X0 = 22.70
for n in ('877', '854', '874', '906', '846'):
    w, h = CAM[n]['taille']; A = np.asarray(photo(n, 0, 0, w, h, 1.0).convert('L'), float); A = G(A, .7); gx, gy = sobel(A, 1), sobel(A, 0); sg = 9
    # on masque les gradients forts (aretes) : normalisation locale
    J11, J22, J12 = G(gx * gx, sg), G(gy * gy, sg), G(gx * gy, sg); th = .5 * np.arctan2(2 * J12, J11 - J22) + np.pi / 2      # direction des rangs
    print('---', n)
    for y in (-.6, -1.6, -2.6, -3.6):
        L = []
        for a in np.arange(-60.2, -72.1, -.6):
            u = proj(n, (X0, y, a))[0]
            if not (15 < u[0] < w - 15 and 15 < u[1] < h - 15): L.append('  .  '); continue
            t = np.tan(th[int(u[1]), int(u[0])])
            # pente p = dx/ds telle que la projection de (p, 0, -1) ait cette direction
            e = .05; P0 = np.array([X0, y, a]); d = lambda p: proj(n, P0 + e * np.array([p, 0, -1]))[0, :2] - proj(n, P0 - e * np.array([p, 0, -1]))[0, :2]
            f = lambda p: (lambda q: q[1] - t * q[0])(d(p)); p0, p1 = f(-1), f(1); p = -1 + 2 * p0 / (p0 - p1); L.append('%5.2f' % p)
        print('y %5.1f' % y, ' '.join(L))
    print('  a      ', ' '.join('%5.1f' % a for a in np.arange(-60.2, -72.1, -.6)))
