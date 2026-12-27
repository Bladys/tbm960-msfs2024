"""Silhouette basse du capot : image de face e1 et quatre photos calees, comparee aux sections du modele. Ecart > 0 : la photo est en dehors du modele."""
from face_cam import *
QE = np.load("face_cam.npy")
def sections(s0=6.0, s1=73.0, pas=1.0):
    out = []
    for s in np.arange(s0, s1, pas):
        d = PC.demi(float(s)); P = np.vstack([d, (d * [-1, 1])[1:-1][::-1]]); out.append(np.c_[P, np.full(len(P), A_S - s)])
    return out
if __name__ == "__main__":
    S_ = sections(); R = [cam(QE, r)[0] for r in S_]
    M = np.array([(3279.1, 1162.7), (3274.8, 1216.2), (3270.5, 1249), (3255.8, 1294), (3226.9, 1350.7), (3210.4, 1402.6), (3187.2, 1445.4), (3165.9, 1472.8), (3138.4, 1503.4), (3114, 1524.7), (3101.8, 1549), (3077.3, 1604), (2936.9, 1704.8), (2935.7, 1738), (2927.8, 1769), (2906.4, 1802.5)])
    D_ = np.array([signe(r, M) for r in R]); i = D_.argmin(0); z = np.array([cam(QE, r)[1].mean() for r in S_])[i]; print("face e1 : ecart (po)", (D_.min(0) / (1000 * np.exp(QE[0]) / z)).round(2), "section s", np.arange(6, 73)[i])
    for s in (10, 15, 20, 25, 30, 35, 41, 50, 60, 69):
        d = PC.demi(float(s)); b = d[d[:, 1] < -14]; x = np.array([0, 3, 6, 8, 10, 12, 14, 16]); j = np.argsort(b[:, 0]); print("s", s, "y(x=0,3,6,8,10,12,14,16)", np.interp(x, b[j, 0], b[j, 1]).round(2))
