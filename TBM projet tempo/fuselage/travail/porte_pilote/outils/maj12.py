from rempl import rempl
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/dessins_fus_porte_pilote.py"; t = open(S, encoding="utf8").read()
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:90]); t = t.replace(a, b)
r("PLI = (1.13, .60, 0) ", "PLI = (1.16, .62, .065) "); r("largeur de chaque cote du pli\n", "largeur de chaque cote du pli, marge au bord\n")
r("pp_limites_h=(9.26, PLI[0] - .015), pp_limites_b=(9.26, PLI[1] - .015)", "pp_limites_h=(9.26, PLI[0] - PLI[2] - .005), pp_limites_b=(9.26, PLI[1] - PLI[2] - .005)")
r('PLI[0] + PLI[1] - .03; t = Toile(l, h)', 'PLI[0] + PLI[1] - 2 * PLI[2] - .01; t = Toile(l, h)'); r("y = Y_ - .47; d = .1255", "y = Y_ - .47; d = .118")
compile(t, "dessins", "exec"); open(S, "w", encoding="utf8", newline="\n").write(t)
rempl("70_details.py", [
 ("PLAC = (-129.70, -120.40, 9.26)                                                      # placard 1 : bouts (a) et longueur [M] trois cameras", "PLAC = (-129.76, -120.34)                                                             # placard 1 : ses deux bouts (a) [M] trois cameras"),
 ("A0, A1, _ = PLAC;", "A0, A1 = PLAC;"), ("H0, H1, H2 = DE.PLI;", "H0, H1, _ = DE.PLI;"),
 ("m = (B_[3, k0] + B_[-4, k0] + B_[3, k1] + B_[-4, k1]) / 4; y = B_[6:9, k0].mean(0) - B_[6:9, k1].mean(0);", "y = _n(B_[6:9, k0].mean(0) - B_[6:9, k1].mean(0)); m = (B_[3, 1] + B_[-4, 1]) / 2 + y * (.005 + h / 2) * (1 if k0 == 0 else -1);"),
 ("(-.12, t), (-.12, 0)], 32, \"joint_blanc\"", "(-.12, t), (-.12, 0)], 28, \"joint_blanc\""),
 ("(-.10, .765), (-.40, .74), (-.40, 0)], 32, \"plastique_noir\"", "(-.10, .765), (-.40, .74), (-.40, 0)], 28, \"plastique_noir\""),
 ("[(-.06, .30), (-.20, .27)], 22, \"noir_mat\"", "[(-.06, .30), (-.20, .27)], 20, \"noir_mat\""),
 ("(.006, .152), (.006, 0)], 14, \"plastique_noir\"", "(.006, .152), (.006, 0)], 12, \"plastique_noir\""),
 ("(tige(.02, .755, .105, 12, \"acier_poli\", .02) + tige(.40, .49, .155, 12, \"acier_poli\", .02))", "(tige(.02, .755, .105, 10, \"acier_poli\", .02) + tige(.40, .49, .155, 10, \"acier_poli\", .02))"),
 ("c = X.enveloppe([(-.68, -.66, .34), (.66, -.58, .34), (-.66, .50, .34), (.60, .60, .34)], 12)", "c = X.enveloppe([(-.68, -.66, .34), (.66, -.58, .34), (-.66, .50, .34), (.60, .60, .34)], 10)")])
rempl("60_champs.py", [("tri=(5200, 4900, 1700)", "tri=(5000, 4750, 1650)")]); print("ok")
