"""section de l'appui de la glace : trois lignes (bord de la glace, haut du placard, bas du placard) vues par trois cameras, a a donne"""
from pts25 import *
from scipy.optimize import least_squares
pj_ = dict(hls=lambda X: ph3(np.atleast_2d(X)), n330=lambda X: N3.p330(np.atleast_2d(X)), t980=lambda X: p980(np.atleast_2d(X)))
L = dict(
 E1=dict(hls=[(400, 459), (500, 444), (540, 438.5), (600, 430.5), (700, 416.5), (800, 400), (900, 385)], n330=[(20, 545), (156, 543), (300, 541)], t980=[(300, 560.1), (340, 567.2), (370, 572.2), (400, 575.5), (415, 579), (430, 581)]),
 E2=dict(hls=[(505, 493), (600, 477), (700, 457.5), (800, 434.5), (900, 418.8), (960, 405.3), (993, 397.5)], n330=[(20, 555), (190, 554), (224, 554), (292, 552.5), (326, 551)], t980=[(430, 581), (460, 589.5), (490, 594.5), (500, 595.3), (508, 597.1), (514, 599)]),
 E3=dict(hls=[(537, 516), (800, 462.6), (900, 440.5), (960, 429.6), (1000, 420.7)], n330=[(20, 564.5), (224, 564), (292, 562.6), (326, 562.5)], t980=[(400, 587.8), (415, 589.5), (430, 592), (445, 593.3), (460, 595.9), (490, 600), (500, 601.8), (508, 603), (514, 604.8)]),
 E4=dict(hls=[(375, 570), (450, 550), (530, 528), (700, 493), (800, 467), (900, 446), (960, 432)]))
dec = dict(hls=(0, 0), n330=(0, 0), t980=(0, 0))
if len(sys.argv) > 1: dec = dict(hls=(2.8, 2.85), n330=(0, -.2), t980=(-6.9, .1))
def ecart(q, pl):
    pl = np.array(pl, float); y = np.interp(q[0], pl[:, 0], pl[:, 1])
    if q[0] < pl[0, 0]: y = pl[0, 1] + (pl[1, 1] - pl[0, 1]) / (pl[1, 0] - pl[0, 0]) * (q[0] - pl[0, 0])
    if q[0] > pl[-1, 0]: y = pl[-1, 1] + (pl[-1, 1] - pl[-2, 1]) / (pl[-1, 0] - pl[-2, 0]) * (q[0] - pl[-1, 0])
    return q[1] - y
S = dict(hls=4, n330=1.5, t980=3)
for a in (-129, -127, -125, -123, -121):
    for e in ("E1", "E2", "E3"):
        def res(v):
            P = np.array([[v[0], v[1], a]]); return [ecart(pj_[c](P)[0] + dec[c], L[e][c]) / S[c] for c in L[e]]
        o = least_squares(res, [23.2, 11.0]); P = np.array([[*o.x, a]]); R_ = REL(P)[:, 0]; r = dict(zip(L[e], np.array(res(o.x)) * [S[c] for c in L[e]]))
        paires = []
        for q in (("hls", "n330"), ("n330", "t980"), ("hls", "t980")):
            f = lambda v: [ecart(pj_[c](np.array([[v[0], v[1], a]]))[0] + dec[c], L[e][c]) for c in q]; u = least_squares(f, o.x); Ru = REL(np.array([[*u.x, a]]))[:, 0]; paires.append("%s-%s w %.2f d %.2f" % (*q, Ru[4], Ru[2]))
        print(a, e, "x %.2f y %.2f  w %.2f d %.2f" % (*o.x, R_[4], R_[2]), "residus", {k: round(float(v), 1) for k, v in r.items()}, "px t980", pj_["t980"](P)[0].round(0), "|", " ; ".join(paires))
