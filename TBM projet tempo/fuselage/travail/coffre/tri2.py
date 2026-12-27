from camera import *
A, B = charge("LVYd_j"), charge("LVY1_j")
def croise(ua, ub):
    p, d = A.pos, A.rayon(ua)[0]; q, e = B.pos, B.rayon(ub)[0]; w = p - q; a, b, c_, x, y = d @ d, d @ e, e @ e, d @ w, e @ w; D = a * c_ - b * b; s = (b * y - c_ * x) / D; t = (a * y - b * x) / D; P, Q = p + s * d, q + t * e; return (P + Q) / 2, np.linalg.norm(P - Q)
L = {"poussoir": ((978, 192), (880, 5)), "bandeau bord bas ar": ((980, 212), (880, 42)), "bandeau bord bas milieu": ((900, 215), (700, 43)), "tab bord av haut ar": ((976, 249), (948, 51)), "tab bord bas ar": ((976, 253), (940, 62)), "tab milieu": ((920, 251), (757, 58)), "rotule basse": ((855, 273), (477, 430)), "coffret creme hd": ((879, 361), (549, 266)), "coin bas av levre int": ((852, 410), (487, 668))}
for k, (u, v) in L.items():
    P, e = croise(np.array(u, float), np.array(v, float)); X = S.flanc(np.array([P[1]]), np.array([min(P[2], -73.2)]), 1)[0]; print("%-28s %s  ecart %.2f  retrait %.2f" % (k, np.round(P, 1), e, X[0] - P[0]))
def ligne(cam, uv, xs): return "  ".join("x%g(%.1f,%.1f)" % (x, *cam.sur_plan(np.array(uv, float), 0, x)[0][1:]) for x in xs)
print("LVY1 : pour chaque pixel, (y, a) selon x")
for k, uv in dict(corps_verin_h=(480, 15), corps_verin_b=(478, 262), collier_h=(478, 140), collier_b=(478, 185), rotule_b=(477, 430), rouleau_h=(498, 80), rouleau_b=(498, 232), u_h=(530, 78), u_b=(528, 228), tube0=(580, 157), tube_h=(640, 133), tube_b=(640, 182), axe_h=(583, 100), axe_b=(573, 195), poignee_h=(706, 118), poignee_b=(706, 250), coffret_hg=(482, 268), coffret_m=(520, 268), coffret_hd=(552, 265), coffret_bg=(482, 440), coffret_bm=(520, 442), coffret_bd=(548, 432), housse_h=(800, 235), housse_g=(680, 350), housse_d=(862, 260), housse_b=(705, 392), cyl_h=(930, 178), cyl_b=(925, 238), cyl_rouge_b=(925, 266), tige_h=(935, 155), fond_h=(800, 113), mur_ar=(945, 200), mur_ar_b=(935, 420), mur_av_bas=(523, 610)).items():
    print("  %-14s" % k, ligne(B, uv, (23, 21, 18, 14, 10, 5, 0, -5, -10, -15)))
print("LVYd")
for k, uv in dict(corps_h=(876, 165), corps_b=(858, 235), rotule=(855, 273), feu_g=(903, 209), feu_d=(946, 207), conn1=(885, 235), conn2=(914, 238), conn3=(935, 240), tube=(949, 235), mur_ar=(960, 320), ouv1=(862, 322), ouv2=(927, 318)).items(): print("  %-14s" % k, ligne(A, uv, (25, 24, 23, 21, 18, 14, 10, 5, 0, -5)))
