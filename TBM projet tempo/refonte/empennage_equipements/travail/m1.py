import sys; sys.path.insert(0, sys.argv[1]); from remplace import remplace
F = sys.argv[2]
remplace(F, [
# ---- coin : lignes qui finissent dans le plan du joint du cone
("def coin(u, wf, tf, tp, hf, hp, fond=.10):\n", '''_BOUT = []


def _glisse(u):
    """part (0 à 1) du glissement qui amène les lignes de l'emplanture dans le plan du joint avant du cône : rien au nez, tout au droit du joint, rien loin derrière."""
    v = np.abs(u); e = np.clip(np.where(v < 12.4, (v - 7) / 5.4, (17.4 - v) / 5), 0, 1); return e * e * (3 - 2 * e)


def coin(u):
'''),
("    ac = np.minimum(a, ba_plan(x) - 3.0); G = np.stack([x, milieu_plan(x, ac), ac], 1); D = np.where(((C - G) * D).sum(1)[:, None] < 0, -D, D)\n\n    def f(w, d): Q = C + D * np.broadcast_to(w, u.shape)[:, None]; return coque(th_y(Q[:, 1], Q[:, 2]), Q[:, 2], d)\n",
'''    ac = np.minimum(a, ba_plan(x) - 3.0); G = np.stack([x, milieu_plan(x, ac), ac], 1); D = np.where(((C - G) * D).sum(1)[:, None] < 0, -D, D); e = _glisse(u); k = (u > 0).astype(int)
    if not _BOUT: _BOUT.append(None); _BOUT[0] = coin(np.array([-12.4, 12.4]))[5:]
    q0, d0 = _BOUT[0] or (np.zeros((2, 3)), np.zeros((2, 3))); pente = T_ / np.where(np.abs(T_[:, 2:]) < .3, 1, T_[:, 2:]); C0, D0 = C, D

    def f(w, d): w = np.broadcast_to(w, u.shape); Q = C0 + D * w[:, None] + (e * (A_JOINT - q0[k, 2] - d0[k, 2] * w))[:, None] * pente; return coque(th_y(Q[:, 1], Q[:, 2]), Q[:, 2], d)
'''),
("        xq = x + np.broadcast_to(w, u.shape); g = lambda r, x: np.stack([x, np.where(r < 0, y_plan(x, ba_plan(x) - r * r, 1), y_plan(x, ba_plan(x) - r * r, -1)), ba_plan(x) - r * r], 1); n =",
 "        xq = x + np.broadcast_to(w, u.shape); da = e * (A_JOINT - ba_plan(q0[k, 0] + np.broadcast_to(w, u.shape)) + 12.4); g = lambda r, x: np.stack([x, np.where(r < 0, y_plan(x, ba_plan(x) - r * r + da, 1), y_plan(x, ba_plan(x) - r * r + da, -1)), ba_plan(x) - r * r + da], 1); n ="),
("    return f, p, C, Nf, D\n", "    C = C0 + (e * (A_JOINT - q0[k, 2]))[:, None] * pente; return f, p, C, Nf, D, C0, D0      # les lignes glissent le long du plan et de la coque : toutes finissent ensemble dans le plan du joint, sans être coupées\n"),
# ---- largeurs
("_UC = np.r_[-12.4,", "_UC = np.r_[-12.38,"), (" 9.6, 11.26, 12.4] ", " 9.6, 11.26, 12.38] "),
("W_BRIDE = _u((-12.4, 1.85), (-8.3, 1.95), (-4.6, 2.15), (-2, 2.05), (-1, 2.1), (0, 2.5),", "W_BRIDE = _u((-12.4, 1.85), (-8.3, 1.96), (-4.6, 2.08), (-2, 2.16), (-1, 2.26), (0, 2.5),"),
("W_CONGE = _u((-12.4, .3), (-10.7, .75), (-8.3, .85), (-4.6, 1.05), (-1, 1.15), (0, 1.3),", "W_CONGE = _u((-12.4, .30), (-10.7, .40), (-8.3, .62), (-6.3, .84), (-4.6, 1.0), (-1, 1.15), (0, 1.3),"),
("(10.7, .42), (12.4, .2)) ", "(10.7, .39), (12.4, .30)) "),
("W_LEVRE = _u((-12.4, .42), (-10.7, 1.5), (-8.5, 2.1), (-6.5, 2.7), (-4.7, 3.2), (-3.07, 3.4),", "W_LEVRE = _u((-12.4, .42), (-10.7, .66), (-8.5, 1.24), (-6.5, 2.04), (-4.7, 2.82), (-3.07, 3.25),"),
("(8.5, .50), (10.7, .42), (12.4, .30)) ", "(8.5, .50), (10.7, .44), (12.4, .40)) "),
# ---- collet
("    f, p, C, Nf, D = coin(u, 0, 0, 0, 0, 0); wf, tf, wl = W_BRIDE(u), W_CONGE(u), W_LEVRE(u); wp = np.maximum(wl - .32, .45 * wl); A, Bp = f(tf, .055), p(wp, .10); K = C + .06 * Nf;",
 "    f, p, C, Nf, D = coin(u)[:5]; wf, tf, wl = W_BRIDE(u), W_CONGE(u), W_LEVRE(u); wp = np.maximum(wl - .32, .45 * wl); m = np.clip((np.abs(u) - 8.4) / 4, 0, 1); m = m * m * (3 - 2 * m); hb, hl = .055 - .035 * m, .10 - .075 * m; A, Bp = f(tf, hb), p(wp, hl); K = C + (hb * 1.1)[:, None] * Nf;"),
("f(wf - .014, .040), f(wf - .060, .055), f(wm, .055), A]", "f(wf - .014, hb - .015), f(wf - .060, hb), f(wm, hb), A]"),
("[Bp, p(wl - .08, .10), p(wl - .014, .072), p(wl, -.03)]", "[Bp, p(wl - .08, hl), p(wl - .014, .72 * hl), p(wl, -.03)]"),
("    r = np.linspace(-1, 1, 421) * math.sqrt(12.4);", "    r = np.linspace(-1, 1, 421) * math.sqrt(12.38);"),
("(grille_collet(np.clip(q(r + e), -12.4, 12.4))[0] - grille_collet(np.clip(q(r - e), -12.4, 12.4))[0])", "(grille_collet(np.clip(q(r + e), -12.38, 12.38))[0] - grille_collet(np.clip(q(r - e), -12.38, 12.38))[0])"),
("""    for i in (0, -1): d = A_JOINT + .02 - G[i, :, 2]; G[i, :, 2] += d; G[i, :, 0] += .165 * d; O[i] += [.165 * (A_JOINT + .02 - O[i, 2]), 0, A_JOINT + .02 - O[i, 2]]      # bouts droits, contre le joint avant du cône
""", ""),
])
s = open(F, encoding="utf-8").read(); a = s.index("H_JOINT = {1:"); b = s.index("# ================================================================== pied de dérive, tablier"); n = '''J_CONE = _u((12.4, .30), (13.4, .245), (15, .21), (24.6, .20), (26.2, .12), (27.1, .03)); J_PLAN = _u((12.4, .42), (13.4, .32), (15, .25), (24.6, .23), (26.2, .13), (27.1, .03))      # joint noir entre le cône et le plan : largeurs sur l'un et sur l'autre ; il prolonge le congé, sans marche, et s'éteint au bout [M N14NX, N2PD de derrière et de profil]


def joint_cone(s):
    """joint de caoutchouc entre le cône et le plan (s = -1 dessus, 1 dessous) : cordon lissé en creux, large d'un tiers de pouce, qui part du bout même du congé, suit toute l'emplanture et s'efface au bord de fuite. Dessous ouvert, noyé."""
    u = lie(12.42, 12.9, 13.5, 14.3, 15.3, 16.5, 17.8, 19.2, 20.6, 22, 23.3, 24.5, 25.5, 26.3, 26.8, 27.1); f, p, C, Nf, D = coin(s * u)[:5]; a, b = J_CONE(u), J_PLAN(u); h = np.interp(u, [12.4, 24.6, 27.1], [.024, .024, .008]); A, B_ = f(a, h), p(b, h); G = np.stack([f(a + .012, -.03), A] + concave(A, C, B_, 2) + [B_, p(b + .012, -.03)], 1); O = C - .12 * Nf
    return nappe(G, "joint_caoutchouc", ref=2) + somme([bouche(np.vstack([G[i], O[i][None]]), "joint_caoutchouc") for i in (0, -1)])


'''
s = s[:a] + n + s[b:]
def r(x, y):
    global s
    assert s.count(x) == 1, (s.count(x), x[:80]); s = s.replace(x, y)
r('''def colle(q, sur, leve=.005, mini=.003):
    """pose une bande sur les vraies faces de sur : ses sommets suivent la tôle, puis une face qu'une arête traverserait monte juste assez. Hors de ces faces, la bande garde sa surface calculée."""''',
'''def colle(q, sur, leve=.010, mini=.008):
    """pose une bande sur les vraies faces de sur : ses sommets suivent la tôle, puis une face qu'une arête traverserait monte juste assez, contrôlée en treize points. Hors de ces faces, la bande garde sa surface calculée."""''')
r('''    for _ in range(2):
        H = np.zeros(len(X))
        for f in F:
            p, n = X[f], N[f]; h = [sur.dessous(c, unit(w)) for c, w in [(p.mean(0), n.mean(0))] + [(.5 * (p[k] + p[k - 1]), n[k] + n[k - 1]) for k in range(len(f))]]; h = [v for v in h if v is not None and abs(v) < .1]
            if h: H[f] = np.maximum(H[f], np.clip(max(h) + mini, 0, .03))''',
'''    for _ in range(4):
        H = np.zeros(len(X))
        for f in F:
            p, n = X[f], N[f]; m, w = p.mean(0), n.mean(0); h = [sur.dessous(c, unit(w)) for c, w in [(m, w)] + [(z * (.5 * (p[k] + p[k - 1])) + (1 - z) * m, z * .5 * (n[k] + n[k - 1]) + (1 - z) * w) for k in range(len(f)) for z in (1.0, .5)] + [(.82 * p[k] + .18 * m, .82 * n[k] + .18 * w) for k in range(len(f))]]; h = [v for v in h if v is not None and abs(v) < .1]
            if h: H[f] = np.maximum(H[f], np.clip(max(h) + mini, 0, .05))
        if H.max() < 1e-4: break''')
r("f = coin(np.array([-12.6, -12.5, -12.4]), 0, 0, 0, 0, 0)[0]; ", "f = coin(np.array([-12.44, -12.42, -12.4]))[0]; ")
r("t0 = float(th_y(17.5, A_JOINT)); t = np.linspace(t0, 2 * np.pi - t0, 40); t = np.where(t > np.pi, t - 2 * np.pi, t); met(\"FUSELAGE\", \"N\", filet(sur_coque(t, np.full(40, A_JOINT)), N, .55)); t = np.linspace(float(th_x(1.24, A_JOINT)), float(th_y(f(.12, 0)[1, 1], A_JOINT)), 11)",
  "t0 = float(th_y(coin(np.array([12.4, 12.42]))[0](.12, 0)[0, 1], A_JOINT)); t = np.linspace(t0, 2 * np.pi - t0, 71); t = np.where(t > np.pi, t - 2 * np.pi, t); met(\"FUSELAGE\", \"N\", filet(sur_coque(t, np.full(71, A_JOINT)), N, .55)); t = np.linspace(float(th_x(1.0, A_JOINT)), float(th_y(f(.12, 0)[1, 1], A_JOINT)), 24)")
r("filet(sur_coque(c * t, np.full(11, A_JOINT)), N, .55)", "filet(sur_coque(c * t, np.full(24, A_JOINT)), N, .55)")
r("a = np.linspace(A_JOINT - .12, -375.4, 9); u, v = th_x(np.full(9, 2.45), a), th_y(np.interp(-a, [365, 376], [24.35, 23.3]), a); m = np.linspace(u[-1], v[-1], 5)[1:-1]; met(\"FUSELAGE\", \"H\", filet(sur_coque(-np.r_[u, m, v[::-1]], np.r_[a, np.full(3, a[-1]), a[::-1]])))",
  "a = np.linspace(A_JOINT - .12, -375.4, 23); u, v = th_x(np.full(23, 2.45), a), th_y(np.interp(-a, [365, 376], [24.35, 23.3]), a); m = np.linspace(u[-1], v[-1], 9)[1:-1]; met(\"FUSELAGE\", \"H\", filet(sur_coque(-np.r_[u, m, v[::-1]], np.r_[a, np.full(7, a[-1]), a[::-1]])))")
r("f, p, *_ = coin(_UC, 0, 0, 0, 0, 0); u = np.interp(np.linspace(0, len(_UC) - 1, 10 * len(_UC)), np.arange(len(_UC)), _UC); f = coin(u, 0, 0, 0, 0, 0)[0]; g = W_BRIDE(u) + .05; q = [filet(regulier(f(g, 0), f(g, 1.0) - f(g, 0), 1.05), \"mastic_peint\", cols=2)]; w = []",
  "r = np.linspace(-1, 1, 801) * math.sqrt(12.38); u = r * np.abs(r); f = coin(u)[0]; g = W_BRIDE(u) + .05; q = [filet(regulier(f(g, 0), f(g, 1.0) - f(g, 0), .62), \"mastic_peint\", cols=2)]; w = []")
r("for k in (_UC < -.0001, _UC > 3.9): u = _UC[k]; f, p, *_ = coin(u, 0, 0, 0, 0, 0); g = W_LEVRE(u) + .035; w.append(filet((p(g, 0), unit(p(g, 1.0) - p(g, 0))), N, .5))",
  "for u in (-np.linspace(math.sqrt(12.38), .012, 90) ** 2, np.linspace(math.sqrt(3.9), math.sqrt(12.38), 40) ** 2): p = coin(u)[1]; g = W_LEVRE(u) + .035; w.append(filet(regulier(p(g, 0), p(g, 1.0) - p(g, 0), .5), N, .5))")
open(F, "w", encoding="utf-8", newline="\n").write(s)
