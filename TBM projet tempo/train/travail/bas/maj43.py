p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("RE = [0, 1.3, .40, 0, 0, .7] + [0] * (len(E) - 6); ext = fd._polygone(adouci(E, RE, 7))",
  "RE = [0, 1.3, .40, 0, 0, .7] + [0] * (len(E) - 6); ext = fd._polygone(adouci(E, RE, 7)); plein = fd._polygone(adouci(E[:7], RE[:6] + [0], 7)); vide = fd._polygone([(-xi, -1.5)] + arche(5, haut) + [(xi, -1.5)])      # plein : contour sans le passage ; vide : le passage")
r("    def flanc(P, fin=.64):", "    def flanc(P, fin=.64, e=ext):")
r("return (ext(P[:, :2]) - .004 +", "return (e(P[:, :2]) - .004 +")
r("dalle = _i2r(lat, np.maximum(w - np.interp(s, S_E, ep), -w - np.interp(s, S_E, em)),", "hd = np.interp(s, S_E, ep) - (.038 * np.clip((1.50 - np.abs(x)) / .25, 0, 1) * np.clip((1.20 - s) / .15, 0, 1) if haut else 0); dalle = _i2r(lat, np.maximum(w - hd, -w - np.interp(s, S_E, em)),")
r("h = np.where(w > wc, np.interp(s, S_E, ep) - wc,", "h = np.where(w > wc, hd - wc,")
r("bos = union(cylindre((c * x0, 0, 0), (c * x1, 0, 0), r1, .06), cylindre((c * x0, sp, wp), (c * x1, sp, wp), rp, .06), r=.05)",
  "xa = x0 - .12; bos = inter(union(cylindre((c * xa, 0, 0), (c * x1, 0, 0), r1, .06), cylindre((c * xa, sp, wp), (c * x1, sp, wp), rp, .06), r=.05), lambda P: x0 - np.abs(P[:, 0]), r=.015); dehors = lambda P: flanc(P, .98 if haut else 1.0, plein)      # face interieure usinee, arete vive [P]")
r("a, b = sorted((c * x0, c * (x1 + .02)))", "a, b = sorted((c * xa, c * (x1 + .02)))")
r("inter(prisme([(0, 0), (1.62, 0), (1.62, .03), (.42, .56), (0, .56)], PYZ, a, b, .08), large, r=.10)", "inter(inter(prisme([(0, 0), (1.62, 0), (1.62, .7), (0, .7)], PYZ, a, b, 0), pente, r=.08), dehors, r=.10)")
r("a, b = sorted((c * x0, c * x1)); large", "a, b = sorted((c * xa, c * x1)); large")
r("inter(prisme([(0, 0), (1.0, 0), (1.0, ep[1] - .01), (0, .42)], PYZ, a, b, .05), large, r=.06)", "inter(prisme([(0, 0), (1.0, 0), (1.0, ep[1] - .01), (0, .42)], PYZ, a, b, .05), dehors, r=.06)")
r("    ox = (oeil[0] + oeil[1]) / 2; f = union(f, cylindre(", "    f = inter(f, lambda P: -vide(P[:, :2]), r=.012); ox = (oeil[0] + oeil[1]) / 2; f = union(f, cylindre(")
r("    def corps(P):\n", """    def pente(P):                                                                                                                      # avant des pieds du compas superieur : il descend dans la poche, plus vite du cote du passage, ou il rejoint la levre [P]
        t = lambda v: (lambda k: k * k * (3 - 2 * k))(np.clip(v, 0, 1)); return .90 * (P[:, 2] - .56 + .4417 * np.maximum(P[:, 1] - .42, 0) + .13 * t((1.46 - np.abs(P[:, 0])) / .27) * t((P[:, 1] - .28) / .48))

    def corps(P):
""")
r("(1.25, .76), (1.25, 1.00), (1.12, 1.155), (1.02, 1.215),", "(1.25, .76), (1.25, 1.06), (1.14, 1.175), (1.02, 1.225),"); r("(-1.02, 1.215), (-1.12, 1.155), (-1.25, 1.00), (-1.25, .76),", "(-1.02, 1.225), (-1.14, 1.175), (-1.25, 1.06), (-1.25, .76),")
r("ARCHE_H = [(-1.185, .50), (-1.16, .76), (-1.05, .965), (-.85, 1.09),", "ARCHE_H = [(-1.185, .50), (-1.182, .70), (-1.162, .84), (-1.13, .93), (-1.07, .995), (-1.0, 1.035), (-.85, 1.09),"); r("(.88, 1.067), (1.06, .925), (1.16, .76), (1.185, .50)]      # le meme", "(.88, 1.075), (1.0, 1.035), (1.07, .995), (1.13, .93), (1.162, .84), (1.182, .70), (1.185, .50)]      # le meme")
r("def axe_pivot(y, z, ra, x0, x1, xi, xe, rj, off, rc, pas, bord):", "def axe_pivot(y, z, ra, x0, x1, xi, xe, rj, off, rc, pas, bord, clair=()):"); r("Releve sur la photo de cote la plus nette.\"\"\"", "Releve sur la photo de cote la plus nette.\n    clair : [(angle au-dessus de l'horizontale avant, demi-ouverture)] : le mastic laisse voir la rondelle par endroits seulement [P].\"\"\"")
r("j = revx([(c * u, q) for u, q in P][::c], y, z, 20, m, ferme=True, fins=[m, m, a, m, m, m]); e = j.v - [0, y, z]; R = np.hypot(e[:, 1], e[:, 2]);",
  "j = revx([(c * u, q) for u, q in P][::c], y, z, 20, m, ferme=True, fins=[m, m, a, m, m, m]); e = j.v - [0, y, z]; R = np.hypot(e[:, 1], e[:, 2]); g = np.degrees(np.arctan2(e[:, 1], e[:, 2])); u = np.abs(e[:, 0]); o = .055 + .05 * _onde(j.v, 5.0, 2 * c + z)\n        for t, l in clair: o = np.maximum(o, l * np.clip(1.5 - np.abs((g - t + 180) % 360 - 180) / 18, 0, 1))\n        k = np.abs(R - rj + .026) < 1e-6; j.v[k, 0] = (c * (b0 + d * (.5 + np.sign(u - b0 - d / 2) * np.clip(o, .02, .47))))[k];")
r("1.985, X_PATTE, XI_H, .67, (0, 0), .50, .10, (-.03, R_AXE + .004))", "1.985, X_PATTE, XI_H, .67, (0, 0), .50, .10, (-.03, R_AXE + .004), [(27, .44), (150, .3), (-100, .25)])")
r("1.97, X_NEZ, X_PIED[0], .60, (.078, -.045), .425, .04, (.004, R_AXE_B - .012))", "1.97, X_NEZ, X_PIED[0], .60, (.078, -.045), .425, .04, (.004, R_AXE_B - .012), [(0, .13), (130, .3), (-110, .25)])")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
