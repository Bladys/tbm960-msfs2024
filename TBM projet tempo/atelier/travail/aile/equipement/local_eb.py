# recale localement la caméra EBACE 554 sur le radôme (déjà calé en 3D par F-HEGM) : similitude 2D pixels observés -> pixels de la caméra
import numpy as np, math
from trc import *
RD = G.RADAR; CABRE = 2.3 * math.pi / 180; ROULIS = 7.5 * math.pi / 180
UR = np.array([0.0, math.sin(CABRE), math.cos(CABRE)]); OR = np.array([178.0, -4.45, -128.9]); e = np.array([-math.sin(ROULIS), math.cos(ROULIS), 0.0]); EY = e - (e @ UR) * UR; EY /= np.linalg.norm(EY); EX = np.cross(EY, UR)
def pt(phi, z, r): f = math.radians(phi); return OR + UR * z + r * (EX * math.sin(f) + EY * math.cos(f))
B = cam("eb554")
def silhouette(z, r, signe):
    P = np.array([pt(p, z, r) for p in range(0, 360, 2)]); q = proj(B, P); k = np.argmin(q[:, 1] * signe); return q[k]
bout = np.array([pt(p, 16.1 - .02 * j, 5.93 * math.sqrt(max(1 - (((16.1 - .02 * j) - 5) / 11.1) ** 2, 0))) for j in range(0, 60) for p in range(0, 360, 10)]); qb = proj(B, bout); nez = qb[qb[:, 0].argmin()]
MOD = np.array([proj(B, pt(45, 0, 6.05)), proj(B, pt(90, 0, 6.05)), proj(B, pt(135, 0, 6.05)), nez, silhouette(0, 5.93, 1), silhouette(0, 5.93, -1), silhouette(5, 5.93, 1)])
OBS = np.array([(1607, 1195.3), (1608, 1244), (1605.5, 1294.7), (1410.8, 1245), (1609, 1180.5), (1605, 1318), (1546, 1180)])
print("modele projete"); print(MOD.round(1)); print("ecart observe - modele"); print((OBS - MOD).round(1))
def simil(P, Q):      # Q = s R P + t (moindres carres), points complexes
    p, q = P[:, 0] + 1j * P[:, 1], Q[:, 0] + 1j * Q[:, 1]; A = np.stack([p, np.ones(len(p))], 1); (a, b), *_ = np.linalg.lstsq(A, q, rcond=None); return a, b
W = [0, 1, 2, 3]; a, b = simil(OBS[W], MOD[W]); print("echelle %.4f rotation %.2f deg" % (abs(a), math.degrees(np.angle(a))), "translation au radar", (a * complex(1608, 1244) + b - complex(1608, 1244)))
def corrige(p): z = a * (p[0] + 1j * p[1]) + b; return z.real, z.imag
if __name__ == "__main__":
    print("residus px", [(np.array(corrige(o)) - m).round(1).tolist() for o, m in zip(OBS, MOD)])
