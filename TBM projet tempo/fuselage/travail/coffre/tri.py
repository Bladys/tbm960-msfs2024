from camera import *
A, B = charge("LVYd"), charge("LVY1")
def croise(ua, ub):
    p, d = A.pos, A.rayon(ua)[0]; q, e = B.pos, B.rayon(ub)[0]; w = p - q; a, b, c_, x, y = d @ d, d @ e, e @ e, d @ w, e @ w; D = a * c_ - b * b; s = (b * y - c_ * x) / D; t = (a * y - b * x) / D; P, Q = p + s * d, q + t * e; return (P + Q) / 2, np.linalg.norm(P - Q)
L = {"poussoir": ((978, 192), (880, 5)), "bandeau, bord bas, au droit du poussoir": ((980, 212), (880, 44)), "tablette, bout arriere du bord avant (haut)": ((976, 249), (948, 51)), "tablette, bout arriere (bas)": ((976, 253), (940, 62)),
     "tablette, bord avant milieu": ((920, 251), (757, 60)), "levre arriere interieure mi-hauteur": ((1022, 300), (1003, 160)), "levre avant interieure": ((846, 300), (463, 180)), "rotule basse (LVYd 855,274 reflet)": ((857, 274), (477, 430)), "coin bas avant levre int": ((852, 410), (487, 668))}
for k, (u, v) in L.items(): P, e = croise(np.array(u, float), np.array(v, float)); X = S.flanc(np.array([P[1]]), np.array([min(P[2], -73.2)]), 1)[0]; print("%-46s %s  ecart %.2f  retrait %.2f" % (k, np.round(P, 1), e, X[0] - P[0]))
print("--- plans pour LVY1")
def plan(cam, uv, x): return np.round(cam.sur_plan(np.array(uv, float), 0, x)[0], 1)
for k, uv in dict(coffret_hg=(482, 268), coffret_hd_face=(520, 268), coffret_hd_ar=(552, 265), coffret_bg=(481, 440), coffret_b_ar=(552, 440), rouleau_h=(500, 80), rouleau_b=(498, 232), patte_u_h=(530, 78), patte_u_b=(528, 228), tube_axe=(580, 157), tube_loin=(700, 155), poignee_h=(706, 118), poignee_b=(706, 250), housse_g=(690, 350), housse_h=(800, 235), verrou_h=(935, 155), verrou_b=(925, 410), tablette_fd=(930, 113), tablette_fg=(700, 100)).items():
    print("%-14s" % k, " ".join("x%g %s" % (x, plan(B, uv, x)[1:]) for x in (23, 20, 16, 12, 8, 4, 0, -5, -10, -15)))
