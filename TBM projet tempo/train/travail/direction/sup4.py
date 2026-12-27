"""sup4.py [npz] [k] : les deux leviers bas (banc d'essai aux cotes reelles) sur leurs quatre photos, avec les poses communes de leviers_bas6."""
from trace import *
f = sys.argv[1] if len(sys.argv) > 1 else "basr.npz"; k = float(sys.argv[2]) if len(sys.argv) > 2 else 1.6; v = np.load(D + "leviers_bas6.npz")["v"]; YB0 = K.DIR_ARBRE["y"][0] + .15
for i, (ph, noms, s, cadre) in enumerate((("steer3_00", ["DIR_LEVIER_BAS_G", "DIR_VISSERIE_BAS_G"], 1, (45, 185, 925, 495)), ("steer3_01", ["DIR_LEVIER_BAS_G", "DIR_VISSERIE_BAS_G"], 1, (60, 160, 910, 480)), ("steer2_20", ["DIR_LEVIER_V", "DIR_VISSERIE_BAS_D"], -1, (20, 100, 925, 555)), ("steer2_21", ["DIR_LEVIER_V", "DIR_VISSERIE_BAS_D"], -1, (0, 110, 930, 565)))):
    if len(sys.argv) > 3 and str(i) not in sys.argv[3]: continue
    L = [(n, V - np.array([s * K.DIR_ARBRE["x"], YB0, K.DIR_ARBRE["z"]]), T, N, c) for n, V, T, N, c in charge(f, noms)]; planche(ph, L, v[6 * i:6 * i + 6], "tmp4.jpg", k, cadre); im = Image.open(D + "photo/tmp4.jpg").copy(); w = (im.width - 20) // 3
    W = Image.new("RGB", (w, 3 * im.height + 12), "white")
    for j in range(3): W.paste(im.crop((j * (w + 10), 0, j * (w + 10) + w, im.height)), (0, j * (im.height + 6)))
    W.save(D + "photo/s4_%d.jpg" % i, quality=88); print(ph, W.size)
