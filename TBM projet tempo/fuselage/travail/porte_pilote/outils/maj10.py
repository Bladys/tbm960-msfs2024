from rempl import rempl
rempl("70_details.py", [
 ("revolution([(-.02, .41), (-.02, .83), (.02, .85), (.40, .85), (.46, .80), (.46, .47), (.40, .41)], 24, \"caoutchouc_noir\", ferme=True, seuil=40).T(M) + revolution([(-.02, .345), (-.02, .42), (.52, .42), (.53, .40), (.53, .36)], 20, \"alu_brosse\", ferme=True, seuil=40).T(M)",
  "revolution([(-.02, .41), (-.02, .845), (.41, .845), (.46, .79), (.46, .47), (.40, .41)], 20, \"caoutchouc_noir\", ferme=True, seuil=40).T(M) + revolution([(-.02, .345), (-.02, .42), (.52, .42), (.535, .36)], 16, \"alu_brosse\", ferme=True, seuil=40).T(M)"),
 ("c = X.enveloppe([(-.68, -.66, .34), (.66, -.58, .34), (-.66, .50, .34), (.60, .60, .34)], 16)", "c = X.enveloppe([(-.68, -.66, .34), (.66, -.58, .34), (-.66, .50, .34), (.60, .60, .34)], 12)"),
 ("bo = X.bloc(X.enveloppe([(x, y - .40, .42), (x, y + .78, .37)], 18), .09, .46, .05, \"or_anodise\", trous=[X.enveloppe([(x, y - .02, .25), (x, y + .62, .22)], 14)])", "bo = X.bloc(X.enveloppe([(x, y - .40, .42), (x, y + .78, .37)], 14), .09, .46, .05, \"or_anodise\", trous=[X.enveloppe([(x, y - .02, .25), (x, y + .62, .22)], 10)])"),
 ("np.r_[np.arange(0, 3.1, .5), np.linspace(3.1, 21.5, 8), np.arange(21.5, 26.2, .55), np.linspace(26.2, 34.0, 4), np.arange(34.0, 38.6, .65), np.arange(38.6, 46.0, .9), np.linspace(46.4, 62.5, 7), np.arange(62.5, TV0 - .2, .5)]", "np.r_[np.arange(0, 3.1, .62), np.linspace(3.1, 21.5, 6), np.arange(21.5, 26.2, .7), np.linspace(26.2, 34.0, 3), np.arange(34.0, 38.6, .8), np.arange(38.6, 46.0, 1.2), np.linspace(46.4, 62.5, 6), np.arange(62.5, TV0 - .2, .62)]"),
 ("f = np.arange(30, 151, 30) * RAD", "f = np.arange(36, 145, 36) * RAD")])
rempl("40_poignee.py", [("(zb + .13, .655), (zb + .075, .605)], 32, \"garniture_noire\"", "(zb + .13, .655), (zb + .075, .605)], 28, \"garniture_noire\"")])
rempl("30_cadre.py", [('gr = gr + bande(a, b, "gris_boitier", 3.0)', 'gr = gr + bande(a, b, "gris_boitier", 3.4)'), ("        s = pas_s(a, b, pas=3.4); q, w, _ = au(s); P = K.point(q); D = K.point(q + .1 * w) - P;", "        s = pas_s(a, b, pas=3.8, tol=.03, fin=.7); q, w, _ = au(s); P = K.point(q); D = K.point(q + .1 * w) - P;")])
rempl("60_champs.py", [("tri=(5300, 5000, 1800)", "tri=(5200, 4900, 1700)")])
print("ok")
