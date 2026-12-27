from pts25 import *
CV0, LV0 = Q.CV0, Q.LV0; W0 = T._dehors(CV0)
print("silhouette de l'appui dans t980 : photo x 215:544? 260:553.9 300:560.1 340:567.2 370:572.2 400:575.5 430:581")
def ligne(w, d):
    k = np.nonzero((LV0[:-1] > 2) & (LV0[:-1] < 22))[0]; P = Q.K.point(CV0[k] + w * W0[k], np.full(len(k), d)); q = p980(P); o = np.argsort(q[:, 0]); return [round(float(np.interp(x + 6.9, q[o, 0], q[o, 1])), 1) for x in (215, 260, 300, 340, 370, 400, 430)]
for n, w, d in (("E1 mesure", -.27, -1.0), ("nez du module", -.31, -1.45), ("nez haut", -.30, -1.36), ("levre vitrage", -.38, -1.12), ("levre vitrage b", -.38, -1.28), ("w -.25 d -1.12", -.25, -1.12)): print("%-18s" % n, ligne(w, d))
# coins de V0
for s in np.arange(18, 28, .5): i = int(np.abs(LV0[:-1] - s).argmin()); print("s %.1f" % s, CV0[i].round(2), W0[i].round(2), end=" ; ")
