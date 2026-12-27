from pts25 import *
s_ar = Q.s_y(Q.Y_CLAIR_AR, True); dz = Q.DEMI_REC
s = Q.pas_s(s_ar, Q.S_RECEPT[0] - dz, pas=2.6, tol=.02, fin=.55); print("clair", len(s), s.round(2))
s = Q.pas_s(pas=3.4, tol=.02, fin=.55); print("cadre", len(s), s[(s > 55) & (s < 68)].round(2)); s = Q.pas_s(pas=3.2, tol=.018, fin=.55); print("joint", len(s), s[(s > 55) & (s < 68)].round(2))
print("TRANS", Q.TRANS); S_ = np.arange(57, 67, .5); h = Q.ch(S_); D0 = -.10 - 1.13 * h; print("D0", dict(zip(S_, D0.round(3))))
