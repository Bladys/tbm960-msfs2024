from cam import *
p = np.load(W + "cam1b.npy"); so = np.load(W + "soleil.npy"); U = Image.open(REF + "user_1.png").convert("RGB"); print(U.size)
r = tuple(map(int, sys.argv[1:5])); f = float(sys.argv[5]); n = sys.argv[6]
S = Scene(["FUSELAGE", "CAPOT", "HELICE", "AILE_GAUCHE", "AILE_DROITE", "TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT", "MOTEUR", "COCKPIT"], OUVERT, q=4096)
im, Q, Z = zone(S, p, r, f, None, soleil=tuple(so), ombres=True, ss=1); a = U.crop(r).resize(im.size, Image.LANCZOS); planche([a, im], W + "u1_%s.png" % n, im.size[1], titres=["JEU (user_1)", "MON RENDU"], col=1 if im.size[0] > 1.3 * im.size[1] else 2); noms(S, Q, .01)
