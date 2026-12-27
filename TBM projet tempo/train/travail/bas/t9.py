from face import *
from PIL import Image
from scipy.ndimage import map_coordinates
im = np.asarray(Image.open(m.TR + "/" + m.VUES["ydy4d3"]["fichier"]).convert("L"), float)
def prof(v, A, B, g, nom, X):
    pA, pB = m.proj(v, [[X, A[1], A[2]]], g)[0], m.proj(v, [[X, B[1], B[2]]], g)[0]; d = (pB - pA); L = np.linalg.norm(d); d /= L; n = np.array([d[1], -d[0]]); ech = L / math.hypot(A[1] - B[1], A[2] - B[2]); print(nom, "px/in %.1f" % ech, "pivots px", pA, pB, "n", n)
    for t in (.15, .25, .35, .45, .55, .65, .75, .85):
        c = pA + d * L * t; s = np.arange(-1.3, 1.3, .05); Q = c + np.outer(s * ech, n); I = np.mean([map_coordinates(im, [Q[:, 1] + k * d[1], Q[:, 0] + k * d[0]], order=1) for k in (-2, 0, 2)], 0); G = np.gradient(I); i = np.argsort(G); print("  t %.2f" % t, " ".join("%3d" % x for x in I[::2]), "| descente max a %.2f, montee max a %.2f" % (s[G.argmin()], s[G.argmax()]))
prof("ydy4d3", K.COMPAS_HAUT_T, K.COMPAS_GENOU_T, "COMPAS_HAUT", "haut (n vers le dessus)", 0.8)
prof("ydy4d3", K.COMPAS_BAS_T, K.COMPAS_GENOU_T, "COMPAS_BAS", "bas (n vers ...)", 0.8)
