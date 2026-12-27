from trace import *
import unittest.mock as um
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = um.MagicMock()
import pieces_alentour as PA
V = PA.V; G = (0, 255, 0); J = (255, 255, 0); M = (255, 0, 255)
T = PA.allege(PA.souple(PA._tresse_bras(), .5), 5); H = PA._struts(1)['haut']; A = np.array(H)
C = PA._contour_arceau(); C = C[(C[:, 0] > 0) & (C[:, 1] > -4)]; Ar = np.array([(x, y, -3.85 - PA.S_ARCEAU) for x, y in C])
RD = PA.souple([V(14.15, -3.0, 38.7), V(14.75, -.9, 41.9), V(14.95, 1.7, 45.0), V(14.5, 4.9, 46.5), V(13.5, 6.6, 47.4), V(12.3, 7.7, 48.7), V(10.9, 8.95, 50.3), V(9.4, 10.05, 51.7), V(8.35, 10.55, 52.9), V(7.95, 10.6, 53.9)], .5)
TI = PA.souple([V(4.48, 11.04, 41.9), V(5.47, 11.30, 41.25), V(6.75, 11.35, 40.4), V(8.95, 10.62, 38.0), V(10.2, 10.35, 36.95), V(11.5, 9.9, 35.95), V(12.88, 9.1, 35.38)], .5)
L = [(T, .37, G), (PA.droite(*A), .64, J), (Ar, .68, J), (RD, .62, M), (TI, .675, (0, 255, 255))]
if __name__ == '__main__':
    pile([trace('872', (380, 430, 800, 720), 3, L, 'a.jpg'), trace('865', (180, 330, 860, 660), 2.2, L, 'a.jpg'), trace('880', (90, 180, 640, 760), 1.8, L, 'a.jpg'), trace('906', (600, 370, 1147, 640), 2.4, L, 'a.jpg'), trace('877', (60, 110, 800, 480), 1.8, L, 'a.jpg'), trace('892', (0, 20, 1000, 560), 1.5, L, 'a.jpg')], 'T1.jpg')
