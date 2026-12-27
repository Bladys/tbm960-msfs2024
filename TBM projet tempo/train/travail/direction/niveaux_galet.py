import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction"); from pose import *
# repere : origine sur l'axe du moyeu au niveau du dessus, x = +X (vers l'exterieur), y haut, z avant ; galet en x = -3,64, z = +0,17
G = (-3.64, .17); H = (0.0, 0.0)
def res(v, det=False):
    qa, qb, (yj, yb, hb, rj, rh) = v[:6], v[6:12], v[12:17]; L = []
    for q, obs in ((qa, [(G, rj, yj, -1, (197, 322)), (G, rj, yj, 1, (306, 339.5)), (G, rj, yb, -1, (178.5, 433.5)), (G, rj, yb, 1, (285, 446.5)), (H, rh, 0, 1, (788.5, 418)), (H, rh, hb, 1, (770.5, 541)), (H, rh, hb, -1, (621, 509)), (H, rh, 0, -1, (627.5, 391.5))]),
                   (qb, [(G, rj, yj, -1, (669, 375)), (G, rj, yj, 1, (786, 363)), (G, rj, yb, -1, (689, 495)), (G, rj, yb, 1, (803, 489)), (H, rh, 0, 1, (322, 406)), (H, rh, hb, 1, (326.5, 530))])):
        for c, r, y, s, p in obs:
            L.append(silhouette(c, r, y, q, s)[1] - p)
    # fente, vue arriere : direction (u, v) = (-0,208 ; 0,978), u vers le galet (-x), v vers l'arriere (-z)
    for y, p in ((0, (181.5, 418)), (hb, (188.5, 550))):
        a = np.array([.208 * rh, y, -.978 * rh]); L.append(proj(a, qb)[0] - p)
    L = np.array(L); return L if det else np.r_[L.ravel(), (rj - .375) * 200, (rh - .64) * 200]
best = None
for ra in (-9, 9):
    for rb in (-6, 6):
        qa = depart((0, .1, 1), 7.6, ra); qb = depart((0, .1, -1), 7.6, rb); qa[3:5] = [.2, .4]; qb[3:5] = [-1.5, .4]
        s = least_squares(res, np.r_[qa, qb, -.12, -.95, -.9, .375, .64], loss="soft_l1", f_scale=2.0, max_nfev=400)
        if best is None or s.cost < best.cost: best = s
v = best.x; print("cout", round(best.cost, 2)); print("joint %.3f  bas du bossage %.3f  bas du moyeu %.3f  r bossage %.3f  r moyeu %.3f" % tuple(v[12:])); print(np.round(res(v, True), 1).tolist()); print("cameras", np.round(centre(v[:6]), 2), np.round(centre(v[6:12]), 2))
np.savez("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/pose_galet.npz", steer2_00=v[:6], steer2_01=v[6:12])
def niveau(q, x, z, py):
    f = lambda y: proj(np.array([x, y, z]), q)[0]
    lo, hi = -2.5, 1.0
    for _ in range(50):
        m = (lo + hi) / 2
        if f(m)[1] > py: lo = m
        else: hi = m
    return (lo + hi) / 2, f((lo + hi) / 2)[0]
# contours hauts et bas du bras : lus sur les agrandissements ; le bras va de x = -0,6 a -3,2, z d'axe -(-0,325) -> +0,325 vers l'avant
for nom, q, haut, bas in (("avant", v[:6], [(345, 368), (380, 374.5), (420, 380), (460, 386), (570, 403), (600, 406)], [(300, 428), (340, 435), (380, 442), (420, 447.5), (460, 452), (565, 466), (600, 472)]),
                          ("arriere", v[6:12], [(370, 424), (420, 419), (565, 406.5), (600, 403), (635, 398.5)], [(355, 480), (400, 476), (420, 474.5), (565, 459.5), (600, 457.5), (630, 456.5)])):
    for t, L in (("haut", haut), ("bas", bas)):
        o = []
        for px, py in L:
            # cherche x tel que la colonne corresponde, a la profondeur de l'axe du bras
            x = -2.0
            for _ in range(30):
                y, u = niveau(q, x, .325, py); s = (proj(np.array([x + .01, y, .325]), q)[0][0] - u) / .01; x += (px - u) / s
            o.append((round(float(x), 2), round(float(y), 3)))
        print(nom, t, o)
