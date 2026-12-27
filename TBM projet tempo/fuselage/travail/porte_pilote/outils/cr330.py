from nappe8 import *
A = np.load("ajuste8.npy"); fs = np.array(sorted(Q.FACE_S))
for s in (84, 86, 88, 90, 92, 93, 94, 95, 96, 97, 98, 99, 101, 103):
    D0 = np.interp(s, fs[:, 0], fs[:, 2]); x = [np.interp(s, A[:, 0], A[:, k]) for k in (1, 2, 3)]; q, w, _ = Q.au([s]); o = []
    for D, R, de in ((D0, .38, 0.0), x):
        db = float(Q.d_bride(np.array([s]))[0]) - .02; p = tab(Q.PENTE_C, s) - de / (db - D); Z = coupe(s, D, R, p=p); P = K.point(q + Z[:, :1] * w, Z[:, 1]); i = (Z[:, 0] * .7 - Z[:, 1] * .7).argmax(); o.append((pcam("330", P[i:i + 1])[0].round(1).tolist(), Z[i].round(2).tolist()))
    print("s %5.1f  actuelle px330 %s (e,d) %s   ajustee px330 %s %s" % (s, *o[0], *o[1]))
