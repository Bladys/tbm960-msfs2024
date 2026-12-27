import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "retouche1.py"), encoding="utf-8").read().split("# ---------------------------------------------------------------- formes")[0])
change("pieces_fus_sieges.py", [
 ("elle sort du pli cote paroi, se replie a 45 degres sur le bourrelet, s'affaisse", "elle sort en biais du pli cote paroi, passe le bourrelet, s'affaisse"),
 ("xs = np.array([165, 160, 152, 142, 130, 117, 104, 92, 78, 62, 45, 28, 12, -3, -18, -32, -45, -56, -64, -70.0]); v = (165 - xs) / 235; zc = 30 - 6 * v + 17 * np.sin(math.pi * v) ** 2; T = u(np.stack([np.gradient(xs, v), np.gradient(zc, v)], 1)); Wd = np.stack([T[:, 1], -T[:, 0]], 1); k = lisse(165 - xs, 62, 0)[:, None]; Wd = Wd * (1 - k) + np.array([-1.0, 1.0]) * k",
  "R_ = RS.Courbe([(178, -34), (163, -14), (145, 5), (122, 23), (92, 37), (52, 43), (10, 40), (-30, 32), (-70, 24)]); l_ = np.r_[0, 9, 18, 27, 36, 46, 57, 69, 82, 96, 112, 130, 148, 166, 184, 202, 219, 235, 249, 261, R_.L]; K_ = R_.P(l_); xs, zc = K_[:, 0], K_[:, 1]; T = R_.T(l_); Wd = np.stack([T[:, 1], -T[:, 0]], 1)"),
 ("f = f + EP_SANGLE + .3 + (EP_SANGLE + .5) * lisse(xs, 116, 146);", "f = f + EP_SANGLE + .3;"),
])
p = os.path.join(M, "pieces_fus_sieges.py"); s = open(p, encoding="utf-8", newline="").read(); a = s.index("    r = np.linspace(0, 1, 6); z1 = 30 - W5 / 1.0;"); b = s.index("def bande_sens(G, N):"); e = s.index("def boucle(S0):"); s = s[:a] + "    return p, S0\n\n\n" + s[e:]
compile(s, p, "exec"); open(p, "w", encoding="utf-8", newline="").write(s)
change("pieces_fus_sieges.py", [
 ("h(27), h(14), h(2)];", "h(28), h(16), h(4), h(-8), h(-20)];"), ("hh[-2:] -= [1.0, 2.5];", "hh[-1] -= 1.5;"),
 ("[164, 163.5, 160, 154.5, 151.5, 151, 151]", "[157, 157, 156, 154, 151.5, 151, 151]"),
 ("def capuchon(b):", '''def chape():
    """Chape noire de l'accoudoir central, entre les deux assises, avec son axe chrome."""
    x0 = -10.1 * IN; p = plaque_x(X.adouci([(22, 398), (66, 398), (58, 352), (44, 306), (4, 306), (6, 344)], [2, 2, 10, 8, 8, 12], 30), x0 - 12, 1, 24.0, 2.4, "noir_satin")
    for s in (1, -1): p += tourne([(0, 9.5), (1.6, 9.5), (2.6, 8.4), (2.6, 0)], 16, "chrome").T(cote_x(x0 + s * 12.0, s) @ tra(-s * 38 * MM, 366 * MM, 0))
    return p


def capuchon(b):'''),
 ("cap = en_place(cap + ins, \"AR\", (1,))", "cap = en_place(cap + ins + chape(), \"AR\", (1,))"),
])
change("relief_sieges.py", [("lambda t: 17.0 + 13.0 * lisse(t, 5, 120), -10.1 * IN, (12.0, 5.0))", "lambda t: 19.0 + 11.0 * lisse(t, 5, 120), -10.1 * IN, (20.0, 5.0), 3.6)")])
