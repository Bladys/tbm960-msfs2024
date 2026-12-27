import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from mesure import *
C2, x2, y2, z2 = np.load(os.path.join(D, "reperes.npy"))[:4]
# la boite de l'actionneur dans le repere de la vanne (x interieur, y haut, z arriere)
CO = {"boite_hg": {"874": (515, 378), "906": (640, 335), "873": (410, 282), "865g": (345, 450)}, "boite_hd": {"874": (595, 365), "906": (796, 272), "873": (520, 265), "865g": (460, 432)}, "boite_bg": {"874": (458, 505), "906": (605, 455), "873": (390, 375), "865g": (318, 575)}, "boite_bd": {"874": (600, 455), "906": (850, 380), "873": (512, 357), "865g": (450, 583)},
      "boite_av_h": {"874": (450, 440), "906": (600, 370), "873": (385, 315), "865g": (325, 465)}, "boite_ar_h": {"874": (717, 372), "906": (985, 292), "873": (622, 270), "865g": (692, 440)}, "boite_ar_b": {"874": (738, 455), "906": (1005, 380), "873": (627, 357), "865g": (708, 570)}}
# coin -> (cote x : 0 ext, 1 int ; y : 0 bas, 1 haut ; z : 0 av, 1 ar)
QUI = {"boite_hd": (0, 1, 1), "boite_bd": (0, 0, 1), "boite_bg": (0, 0, 0), "boite_av_h": (0, 1, 0), "boite_ar_h": (1, 1, 1), "boite_ar_b": (1, 0, 1)}
def monde(X): X = np.atleast_2d(X); return C2 + X @ np.stack([x2, y2, z2])
def px(im, X):                                                                      # repere commun (x, y, a modele) -> pixels de l'agrandissement
    M = monde(X); S = np.c_[M[:, :2], -3.85 - M[:, 2]]; u = pj(Q[nom(im)], vraie(S), nom(im)); x, y, k = ZZ[im]; return (u - [x, y]) * k
def coins(p):
    x0, x1, y0, y1, z0, z1, psi, th = p; c, s = np.cos(psi), np.sin(psi); O = {}
    for n, (i, j, k) in QUI.items():
        X = np.array([(x0, x1)[i], (y0, y1)[j], (z0, z1)[k]]); m = np.array([(x0 + x1) / 2, y0, (z0 + z1) / 2]); d = X - m; d = np.array([c * d[0] + s * d[2], d[1], -s * d[0] + c * d[2]]); ct, st = np.cos(th), np.sin(th); d = np.array([d[0], ct * d[1] - st * d[2], st * d[1] + ct * d[2]]); O[n] = m + d
    return O
def f(p, det=False):
    O = coins(p); r = []; E = {}
    for n, L in CO.items():
        if n not in O: continue
        for im, u in L.items(): e = px(im, O[n])[0] - u; k = ZZ[im][2] / 1.65; E[n, im] = e; r.append(e / k)
    return E if det else np.r_[np.concatenate(r), p[6] / .02, p[7] / .01]
s = least_squares(f, [-.6, 2.0, 5.1, 6.65, -7.2, -2.05, 0, 0], loss="soft_l1", f_scale=4); print("boite x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f lacet %.1f tangage %.1f" % (*s.x[:6], *np.degrees(s.x[6:])))
for k, e in f(s.x, True).items(): print("  %-12s %-5s %5.0f %5.0f" % (*k, *e))
# points utiles dans le repere de la vanne et dans celui de la vanne carree
R = json.load(open(os.path.join(D, "points3d.json"))); C1, d1, l1, n1 = np.load(os.path.join(D, "reperes.npy"))[4:8]
for n in ("bossage_ctr", "axe_boss", "manivelle", "manivelle_bas", "corps_haut", "pied_av", "pied_ar", "moteur_or", "moteur_or_bout", "console_verte", "console_u_g", "boite_vis1", "boite_vis2", "boite_conn", "boite_conn_bout", "tole_or_av", "tole_ar_b", "verte_haut", "verte_plaque_h", "verte_plaque_b", "verte_plaque_br", "strut_v_haut", "strut_v_mil", "strut_v_bas", "collier_vert", "raccord_or", "colv_goupille", "vis_haut_vanne", "vis_bas_vanne", "tige_or_bout", "tige_or_ar", "m_noir_h", "m_noir_b", "colv_vert", "descente"):
    X = R[n]; q = np.array([X[0], X[1], -3.85 - X[2]]) - C2; print("%-16s vanne : x %6.2f y %6.2f z %6.2f" % (n, q @ x2, q @ y2, q @ z2))
for n in ("carre_haut", "carre_av", "carre_anneau", "cap_centre", "carre_coiffe", "solenoide", "coll_sup", "rotule1_ctr", "rotule1_haut", "rotule1_bas", "u_avant", "u_bas"):
    X = R[n]; q = np.array([X[0], X[1], -3.85 - X[2]]) - C1; print("%-16s carree : flux %6.2f long %6.2f normale %6.2f" % (n, q @ d1, q @ l1, q @ n1))
