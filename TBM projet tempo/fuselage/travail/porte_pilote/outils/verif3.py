from relief_test import *
t = time.time(); q = np.concatenate([K.point(au([s], e)[0], d) for s, e, d in FACE_S]); r = np.array(REL(q)); print("%.1f s" % (time.time() - t)); np.set_printoptions(precision=2, suppress=True)
print("D - d aux cretes", (r[10] - np.array([p[2] for p in FACE_S])).round(2)); q = np.array(FACE_H); r = np.array(REL(q)); print("D - d face H", (r[10] - r[2]).round(2)); print("pente du puits", r[9])
