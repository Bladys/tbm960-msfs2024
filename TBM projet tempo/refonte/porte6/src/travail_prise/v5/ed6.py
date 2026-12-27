f="src/pieces6_prise.py"; s=open(f,encoding="utf-8").read()
i=s.index("def creux():"); j=s.index("def _nappe(P, N):")
s=s[:i]+'''N_C = 48                                                                              # segments par demi-tour du contour (multiple de 4)
FOND_U = (15.3, 24.6, 34.0, 43.3, 52.6, 62.0, 71.3, 80.7)                             # anneaux du fond : degres sur la demi-ellipse, de la depouille a l'axe (90)


def creux():
    """(rim) points (x, v) du contour sur la surface, bord arrondi et flanc, fond. Le fond est fait d'anneaux reguliers jusqu'a l'axe : stations divisees par 2 puis par 4 a mesure qu'ils raccourcissent, aucun long triangle"""
    A = _axes(); D = A["R"][:, 2]; Pf, E = _profil(); n = N_C; S0 = _stade(R0, n); w = A["nf"]; c0 = (LONG - LARG) / 2; b0 = B0 + LARG / 2; d = math.radians(DEPOUILLE); le = (R0 - E[0, 0]) / math.cos(d); rf = 9.0; h0 = H_CREUX - rf

    def pose(ab, h): x, v = _pied(ab); return surface(x, v) + D * (np.broadcast_to(h, len(x)) / IN)[:, None]

    def normale_(ab, s, r_, h_):
        """normale au point ab, de tangentes : le long du contour, et vers l'axe (s = vers le dehors) ou le profil avance de r_ et s'enfonce de h_"""
        t = np.stack([-s[:, 1], s[:, 0]], 1); f = lambda q: surface(*_pied(q)); m = _u(np.cross(f(ab + t * .5) - f(ab - t * .5), (f(ab - s * .5) - f(ab + s * .5)) * r_ + D * (h_ / IN))); return m * np.sign(m @ w + (m @ -D) * 1e-3)[:, None]
    s = _stade(1.0, n) - _stade(0.0, n); Q = np.r_[Pf, E[:1]]; x, v = _pied(S0); rim = (x, v); P, N = [surface(x, v)], [normale(x, v)]
    for j in range(1, len(Q)): a = (math.pi / 2 - d) * min(j / (len(Pf) - 1), 1); ab = _stade(R0 - Q[j, 0], n); P.append(pose(ab, Q[j, 1])); m = normale_(ab, s, math.cos(a), math.sin(a)); N.append(m * np.sign((m * N[0]).sum(1).mean()) if j == 1 else m * np.sign((m * N[-1]).sum(1))[:, None])
    P, N = np.stack(P), np.stack(N); an = _nappe(P, N)          # fond
    V, M, U, R, F, num = [P[-1]], [N[-1]], [_stade(R0 - Q[-1, 0], n)], [(np.arange(len(S0)), n)], [], len(S0)
    for u in FOND_U:
        k = n if u < 45 else n // 2 if u < 65 else n // 4; a = math.radians(u); ab = _stade(le * math.cos(a), k); s_ = _stade(1.0, k) - _stade(0.0, k); m = normale_(ab, s_, le * math.sin(a), rf * math.cos(a)); g = np.linalg.norm(M[-1][:1] - m[:1], axis=1)[0] > 1; m = -m if g else m; V.append(pose(ab, h0 + rf * math.sin(a))); M.append(m); U.append(ab); R.append((num + np.arange(len(ab)), k)); num += len(ab)
    for (I, a), (J, b) in zip(R[:-1], R[1:]):          # deux anneaux de meme trace ; l'un peut avoir deux fois moins de points par demi-tour
        q = a // b; J_ = np.repeat(J, 1)
        i_, j_ = 0, 0; na, nb = len(I), len(J)
        for z in range(nb):          # segment z de l'anneau interieur : q segments en face sur un demi-tour, 1 sur un cote droit
            p = q if z % (b + 4) < b else 1; I_ = [int(I[(i_ + t) % na]) for t in range(p + 1)]; a0, a1 = int(J[z]), int(J[(z + 1) % nb]); i_ += p
            if p == 1: F.append([I_[0], I_[1], a1, a0])
            else: F += [[I_[0], I_[1], a0, -1], [I_[1], a1, a0, -1], [I_[1], I_[2], a1, -1]]
    J, b = R[-1]; m = np.linspace(-c0, c0, 5)[::-1]; ax_ = np.stack([m, np.full(5, b0)], 1); e = .05; Y = lambda q: surface(*_pied(q)); g = _u(np.cross(Y(ax_ + [e, 0]) - Y(ax_ - [e, 0]), Y(ax_ + [0, e]) - Y(ax_ - [0, e]))); g = g * np.sign(g @ M[-1].mean(0))[:, None]; V.append(pose(ax_, H_CREUX)); M.append(g); U.append(ax_); T = [int(num + t) for t in range(5)]; J = [int(t) for t in J] + [int(J[0])]
    for t in range(b): F.append([J[t], J[t + 1], T[0], -1]); F.append([J[b + 4 + t], J[b + 5 + t], T[4], -1])
    for t in range(4): F.append([J[b + t], J[b + t + 1], T[t + 1], T[t]]); F.append([J[2 * b + 4 + t], J[2 * b + 5 + t], T[3 - t], T[4 - t]])
    f = Maille(np.concatenate(V), np.concatenate(M), np.array(F), np.concatenate(U), MAT); return rim, S0, an, _oriente(f)


'''+s[j:]
open(f,"w",encoding="utf-8",newline="\n").write(s)
