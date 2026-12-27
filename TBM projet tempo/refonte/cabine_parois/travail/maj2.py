import json, os
B = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cabine_parois/src/"
def rem(f, L):
    s = open(B + f, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(B + f, "w", encoding="utf-8", newline="\n").write(s); compile(s, f, "exec") if f.startswith(("pieces", "dessins")) else None
# --- hublots : gradins des vraies photos
rem("bloc_hublot.py", [
 ("CADRE_H = [(-.16, -.33), (-.34, -.52), (-.24, -.76), (.17, -1.06)]      # levre claire vue du dehors, puis deux gradins, de la glace exterieure au dos de la vitre teintee : le lisere clair et gris qui se devine par transparence [P] N960MR",
  "LEVRE_H = [(-.16, -.33), (-.34, -.52)]             # levre claire, vue du dehors\nGRADINS = [(-.32, -.53), (-.155, -.605), (-.115, -.80), (.015, -.85), (.17, -1.06)]      # gradins vus a travers la vitre teintee, de la glace exterieure vers la cabine : marche blanche, contremarche grise, marche blanche, bourrelet gris arrondi [P] N960MR 08, Daher 18, guide 22 et 23"),
 ("(ecart au bord de la vitre, saillie) : filet noir de 2 mm pose sur la vitre, puis jonc metallique de 3 mm", "(ecart au bord de la vitre, saillie) : filet noir de 2 mm pose sur la vitre, puis jonc metallique de 3 mm"),
 ("JONC_H = [(-.090, -.004), (-.006, -.042), (.050, -.136), (.116, -.108)]", "JONC_H = [(-.090, -.004), (-.006, -.042), (.050, -.136), (.124, -.108)]"),
 ('"""(carte, bord de la vitre teintee, bord de l\'embrasure sur la garniture, decalage de niveau) : un point de l\'un pour un point de l\'autre"""', '"""(carte, bord de la vitre teintee, bord de l\'embrasure sur la garniture, decalage de niveau, bord de la vitre en points serres) : un point de l\'un pour un point de l\'autre"""'),
 ("_BORDS[nom] = (k, D[I] + v, R[I] + v, v); return _BORDS[nom]", "_BORDS[nom] = (k, D[I] + v, R[I] + v, v, D + v); return _BORDS[nom]"),
 ("    k, _, R, _ = _bords(nom); Q =", "    k, _, R = _bords(nom)[:3]; Q ="),
])
rem("bloc_cadre.py", [
 ("_, C, R, v = _bords(nom); G = []; cr =", "_, C, R, v, Cf = _bords(nom); G = []; un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9); cr ="),
 ("    for g, H, fi in ((leger(k, courbe(c), .016, 5.0, plan=.016), CADRE_H[:2], [cr]), (leger(k, c, .045, 5.0, plan=.035), [(-.32, -.53)] + CADRE_H[2:], [cr, GRIS])):",
  "    for g, H, fi in ((leger(k, courbe(c), .016, 5.0, plan=.016), LEVRE_H, [\"zp_gradin\"]), (leger(k, c, .045, 5.0, plan=.035), GRADINS, [\"zp_gradin\", \"zp_gradin_gris\", \"zp_gradin\", \"zp_gradin_gris\"])):"),
 ("s = np.clip((-.52 - d) / (-.52 - CADRE_H[-1][1]), 0, 1)", "s = np.clip((-.52 - d) / (-.52 - GRADINS[-1][1]), 0, 1)"),
 ("N *= np.sign(((P.mean((0, 1)) - P[-2]) * N[-1, 0]).sum())\n", "N *= np.sign(((P.mean((0, 1)) - P[-2]) * N[-1, 0]).sum())\n        if H is GRADINS: t = un(P[-1] - P[-2]); N = un(N); N[-1] = [.74 * N[-1, 0] - .67 * t, .74 * N[-1, 1] + .67 * t]                                  # le bourrelet parait rond\n"),
 ("    W = T._dehors(C); L = T.longueur(C); n = len(C); un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9); autour = lambda P: np.roll(P, -1, 0) - np.roll(P, 1, 0); de = -k.normale(C)                                       # de : vers la cabine\n    # filet noir et jonc\n    P = np.array([k.point(C + e * W, D_TEINTE + d) for e, d in JONC_H]);",
  "    # filet noir et jonc : contour plus serre que celui de l'embrasure, car il se decoupe sur la lumiere du verre\n    g = leger(k, Cf, .0065, 3.0, plan=.0065); W = T._dehors(g); de = -k.normale(g)                                       # de : vers la cabine\n    P = np.array([k.point(g + e * W, D_TEINTE + d) for e, d in JONC_H]);"),
 ("np.array([[b[0], b[0]], [b[1], b[2]], [b[2], b[3]]]), L, np.array([500, 500.09, 500.18, 500.27]), [\"joint_noir\", \"alu_brosse\", \"alu_brosse\"]))\n",
  "np.array([[b[0], b[0]], [b[1], b[2]], [b[2], b[3]]]), T.longueur(g), np.array([500, 500.09, 500.18, 500.27]), [\"joint_noir\", \"alu_brosse\", \"alu_brosse\"])); W = T._dehors(C); L = T.longueur(C); autour = lambda P: np.roll(P, -1, 0) - np.roll(P, 1, 0)\n"),
 ('"""encadrement d\'un hublot en nappes : la levre claire et les gradins derriere la vitre teintee ;', '"""encadrement d\'un hublot en nappes : la levre claire et les quatre gradins clairs derriere la vitre teintee ;'),
])
# --- plafond : pas de trou derriere les porte-casques, poses en saillie
rem("pieces_fus_cabine_parois.py", [
 (" + [rond(s * CASQUES[0], CASQUES[1], 1.45, 24) for s in (1, -1)] + [carre(0, b,", " + [carre(0, b,"),
 ("[(7 + i, None, [(0, 0), (.030, .020)", "[(5 + i, None, [(0, 0), (.030, .020)"),
])
F = json.load(open(B + "finitions.py.json", encoding="utf-8")); a, b = F[0]; m = '    # fin cabine_parois\n'; assert b.count(m) == 1
b = b.replace(m, '''    "zp_gradin": ((.560, .565, .560), .40, 0, .02, .04, ((.40, .40, .40), 0), .10, "gradins clairs derriere la vitre teintee des hublots"),
    "zp_gradin_gris": ((.330, .340, .355), .42, 0, .02, .04, ((.30, .30, .30), 0), .10, "gradins gris derriere la vitre teintee des hublots"),
''' + m); json.dump([[a, b]], open(B + "finitions.py.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("ok")
