from rempl import rempl
rempl("50_relief.py", [
 ("LEVRE = [(0.0, -.74, None, .49), (.7, -.60, None, .45), (1.4, -.50, None, .42), (2.1, -.38, .05, .39), (2.8, -.31, .04, .37), (6.0, -.30, .04, .38), (10.5, -.30, .03, .37), (18.2, -.30, .00, .35), (19.6, -.34, .00, .35), (21.0, -.35, .00, .36), (22.4, -.52, None, .42), (23.1, -.92, None, .60), (23.8, -1.30, None, .78), (25.2, -1.38, None, .86), (26.6, -1.38, None, .87),",
  "LEVRE = [(0.0, -.74, None, .49), (.7, -.62, None, .45), (1.3, -.44, .02, .41), (1.8, -.31, .04, .38), (2.8, -.31, .04, .37), (6.0, -.30, .04, .38), (10.5, -.30, .03, .37), (18.2, -.30, .00, .35), (22.2, -.30, .00, .35), (22.8, -.44, .00, .35), (23.2, -.71, .00, .35), (23.5, -1.10, .01, .36), (23.8, -1.27, .11, .49), (24.1, -1.33, .22, .70), (24.4, -1.36, .24, 1.05), (24.7, -1.37, .17, 1.05), (25.0, -1.38, .08, .91), (25.4, -1.38, None, .87), (26.6, -1.38, None, .87),"),
 ("        self.t2b = np.stack(L + [D, ", "        D += pch(G[:, 1], PLI_AR) * lisse_(Xp[..., 1].ravel(), 7.2, 9.4) * (1 - lisse_(Xp[..., 1].ravel(), 15.5, 18.0))\n        self.t2b = np.stack(L + [D, "),
 ("LEVRE, TRANS, D_BRIDE)]", "LEVRE, PLI_AR, TRANS, D_BRIDE)]"), ("[PROF, 19]])", "[PROF, 20]])"),
 ("(69.6, -1.11), (70.7, -.96), (71.7, -.67), (72.4, -.545)", "(69.4, -1.14), (70.0, -1.06), (70.7, -.90), (71.7, -.64), (72.4, -.54)"),
 ("BASE_C = [(0.0, -1.06)", "PLI_AR = [(-147.0, 0.0), (-144.2, -.02), (-143.35, -.06), (-143.0, -.035), (-142.5, .11), (-142.0, .18), (-141.3, .16), (-140.2, .10), (-138.9, .045), (-137.4, 0.0), (-110.0, 0.0)]                    # le montant arriere avance de .3 in sur la face : pli vertical a a -143,2, sous la glace [M] t980_pilote_z : pli et decrochement de la limite claire\nBASE_C = [(0.0, -1.06)")])
t = open("blocs/70_details.py", encoding="utf8").read()
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:90]); t = t.replace(a, b)
i = t.index("    A0, A1 = PLAC;"); j = t.index("    ts = np.r_[0, .05, R_ * .55")
t = t[:i] + '''    A0, A1 = PLAC; k = np.nonzero((LV0[:-1] > 4) & (LV0[:-1] < 19))[0]; g, u0 = np.polyfit(CV0[k, 1], CV0[k, 0], 1); H0, H1, _ = DE.PLI; R_ = .20; lg = (A1 - A0) * math.sqrt(1 + g * g); w = _n([-1.0, g])                         # la plaque suit le bord bas de la glace, droit
''' + t[j:]
r("a_ = A0 + (A1 - A0) * t / lg; q = np.array([ref(a_, CV0[:, 0]), a_]); w = _n([ref(a_, W0[:, 0]), ref(a_, W0[:, 1])]); s = float(LV0[((CV0 - q) ** 2).sum(1).argmin()]); wi, pv, pw", "a_ = A0 + (A1 - A0) * t / lg; q = np.array([g * a_ + u0, a_]); s = max(float(LV0[((CV0 - q) ** 2).sum(1).argmin()]), 2.8); wi, pv, pw")
compile(t, "70", "exec"); open("blocs/70_details.py", "w", encoding="utf8", newline="\n").write(t); print("ok")
