import sys, os
sys.dont_write_bytecode = True
SF = sys.argv[sys.argv.index("--") + 1:][0]; os.environ.setdefault("PP_CACHE", "1")
for p in (os.path.dirname(SF), SF): sys.path.insert(0, p)
import bpy, numpy as np, pieces_fus_porte_pilote as M
R = M.trous_(); F = R["PP_PENE_AR"]; Fi = np.linalg.inv(F); print("fente AR : centre", np.round(F[:3, 3], 2), "X", np.round(F[:3, 0], 2), "Y", np.round(F[:3, 1], 2), "Z", np.round(F[:3, 2], 2), "FENTES", M.FENTES["PP_PENE_AR"])
for nom, m in [("AR", R["voyants"][0]), ("AV", R["voyants"][1]), ("HAUT", R["voyants"][2]), ("LEVIER", R["voyant_levier"])]: print(nom, "centre", np.round(m[:3, 3], 2), "normale", np.round(m[:3, 2], 2), "dans le repere de la fente AR", np.round((Fi @ m[:, 3])[:3], 2))
o1 = M.rep_sur(M.f_haut, (18.85, 22.75, -146.435), (.64, .34, .69)); print("ancien AR", np.round(o1[:3, 3], 2), np.round(o1[:3, 2], 2), "fente", np.round((Fi @ o1[:, 3])[:3], 2))
# la face arriere autour de la fente : normales en fonction de (X, Y) du repere de la fente
for y in np.arange(-2.4, 2.5, .4):
    L = []
    for x in np.arange(-1.6, 1.7, .4):
        try: m = M.rep_sur(M.f_haut, (F @ [x, y, 1.5, 1])[:3], -F[:3, 2]); z = (Fi @ m[:, 3])[2]; L.append("%5.2f/%4.0f" % (z, np.degrees(np.arccos(np.clip(m[:3, 2] @ F[:3, 2], -1, 1)))))
        except SystemExit: L.append("    -     ")
    print("Y %5.2f" % y, " ".join(L))
