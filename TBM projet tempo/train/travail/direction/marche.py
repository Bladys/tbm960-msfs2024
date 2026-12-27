"""marche.py : bout du levier 15000 et du bras a poche du 12000, marche de 0,20 et de 0,09, contre la photo."""
from trace import *
v = np.load(D + "leviers_bas6.npz")["v"]; YB0 = K.DIR_ARBRE["y"][0] + .15; R = []
for i, ph, nom, s, cadre in ((0, "steer3_00", "DIR_LEVIER_BAS_G", 1, (600, 215, 780, 470)), (3, "steer2_21", "DIR_LEVIER_V", -1, (740, 330, 900, 520))):
    for m in (".20", ".09"):
        L = [(n, V - np.array([s * K.DIR_ARBRE["x"], YB0, K.DIR_ARBRE["z"]]), T, N, c) for n, V, T, N, c in charge("bm_%s.npz" % m, [nom])]; planche(ph, L, v[6 * i:6 * i + 6], "tmp4.jpg", 3.4, cadre); R.append(Image.open(D + "photo/tmp4.jpg").copy())
w = max(i.width for i in R); W = Image.new("RGB", (w, sum(i.height for i in R) + 24), "white"); y = 0
for i in R: W.paste(i, (0, y)); y += i.height + 8
W.save(D + "photo/marche.jpg", quality=88); print(W.size)
