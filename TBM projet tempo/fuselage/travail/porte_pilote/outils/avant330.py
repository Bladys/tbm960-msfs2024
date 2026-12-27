from cam330 import *
np.set_printoptions(precision=2, suppress=True)
k9, C9 = F.contour("pilote"); Cs = T.serre(C9, .25, .25)
def plan_d(uv, d):
    """rayon coupe par la surface a la hauteur d"""
    o, D = r330(uv); out = []
    for q in D:
        t = 20.0 + np.arange(0, 60, .05); P = o + t[:, None] * q; pr = prof(P); i = np.nonzero((pr[:-1] < d) & (pr[1:] >= d))[0]; i = i[0] if len(i) else np.abs(pr - d).argmin(); out.append(P[i])
    P = np.array(out); ua = k9.de_points(P); e = T.distance(ua, Cs) * np.where(T.dedans(ua, Cs), -1, 1); return np.c_[P, e]
def plan_a(uv, a):
    o, D = r330(uv); t = (a - o[2]) / D[:, 2]; return o + t[:, None] * D
print("fixations dorees (d -.75) : x y a e"); print(plan_d([(555, 378), (570, 420), (583, 510), (603, 812), (570, 893), (617, 1017), (630, 1235), (608, 1410), (155, 128)], -.75))
print("joint gris bord int et ext (d -.5)"); print(plan_d([(590, 380), (598, 560), (622, 812), (632, 1017), (640, 1235), (625, 1400)], -.5)); print(plan_d([(618, 400), (632, 560), (642, 812), (660, 1017), (690, 1235), (660, 1400)], -.4))
b = plan_d([(590, 770), (585, 700), (575, 620), (563, 520), (553, 440), (538, 360)], -.75); print("base de la garniture creme"); print(b)
c = np.array([(515, 770), (512, 700), (511, 650), (510, 520), (510, 440), (510, 360)], float); print("arete interieure de la garniture, au meme a"); print(np.array([np.r_[plan_a(q, a)[0], prof(plan_a(q, a))[0]] for q, a in zip(c, b[:, 2])]))
print("panneau bas avant, bord droit, a d -1.5 / -2.5"); L = [(550, 960), (575, 1120), (592, 1300), (585, 1400), (540, 1440), (460, 1460)]; print(plan_d(L, -1.5)); print(plan_d(L, -2.5))
print("plaque argentee a d -2.5/-3.5"); L = [(285, 1100), (490, 1055), (492, 1105), (300, 1160)]; print(plan_d(L, -2.5)); print(plan_d(L, -3.5))
print("haut du panneau bas (a d -3)"); print(plan_d([(210, 1190), (350, 1150), (520, 1110)], -3.)); print("vis basses"); print(plan_d([(328, 1400), (498, 1365), (500, 1055)], -2.5))
print("dessous accoudoir / bord", plan_d([(130, 1020), (390, 965), (525, 940)], -5.5))
print("paroi noire arriere du renfoncement : bord interieur (145,1030)(205,1505), base (210,1190)(270,1490)"); print(plan_d([(145, 1030), (205, 1505)], -5.5)); print(plan_d([(210, 1190), (270, 1490)], -3.0))
