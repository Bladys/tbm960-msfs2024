S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/"
s=open(S+"quincaillerie.py",encoding="utf8").read(); a=s.index("def dos_rigide("); b=s.index("# ------------------------------------------------------------------ rails",a)
N='''def contour_dos(sig=15.0):
    """Moitie droite du contour du dos rigide, du pied (i = 0) a la pointe sur l'axe : courbe lisse, epaules et pointe arrondies. Rend (points (x, h), normales vers le dehors) sur une courbe dense."""
    h = np.linspace(-24, 667, 6000); p = np.stack([_r(h), h], 1); p = np.vstack([p, [[0, 675.0]]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = 4000; t = np.linspace(0, s[-1], n); q = np.stack([np.interp(t, s, p[:, i]) for i in range(2)], 1); bas = 2 * q[0] - q[1:601][::-1]; haut = q[::-1][1:601] * [-1, 1]
    from scipy.ndimage import gaussian_filter1d
    q = gaussian_filter1d(np.vstack([bas, q, haut]), sig / (t[1] - t[0]), axis=0)[600:600 + n]; q[-1, 0] = 0; d = np.gradient(np.vstack([q, q[-2:-1] * [-1, 1]]), axis=0)[:-1]; d /= np.linalg.norm(d, axis=1, keepdims=True); return q, np.stack([d[:, 1], -d[:, 0]], 1)


def dos_rigide(n=34, biseau=15.0):
    """Corps du dos, dans D (X, h, f) : le contour lisse, un bord arrondi de largeur constante tout autour (anneaux paralleles au contour), un fond a peine bombe. Le dessous, colle au cuir, n'a pas de faces.
    Rend (piece, normales par coin, bout du pied)."""
    q, m = contour_dos(); ds = np.linalg.norm(np.diff(q, axis=0), axis=1); s = np.r_[0, np.cumsum(ds)]; an = np.unwrap(np.arctan2(m[:, 1], m[:, 0])); k = np.abs(np.gradient(an, s)); w = np.sqrt(k + 2.2e-4); F = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2 * ds)]; i = np.unique(np.searchsorted(F, np.linspace(0, F[-1], n + 1) - 1e-9)); i[-1] = len(q) - 1; q, m = q[i], m[i]; m[-1] = (0, 1); m[0] = (1, 0); n = len(q) - 1
    th = np.radians([0, 32, 62, 90]); C, NN, UV = [], [], []
    for (x, h), (nx, nh) in zip(q, m):
        hi = min(max(h, -24), 667); g = float(_g(hi)); a0 = float(_a(min(max(h - biseau * nh, -24), 660))); pr = min(13.0, (g - a0) * .62); P_, N_, U_ = [], [], []; larg = 0.0; prec = None
        li = biseau if nh < .999 else biseau
        for t in th:
            r = li * (1 - math.sin(t)); f = a0 + pr * (1 - math.cos(t)); v = np.array([x - nx * r, h - nh * r, f]); nn = np.array([nx * math.sin(t) / li, nh * math.sin(t) / li, -math.cos(t) / pr]); nn /= np.linalg.norm(nn); larg += 0 if prec is None else float(np.linalg.norm(v - prec)); prec = v; P_.append(v); N_.append(nn); U_.append((x + nx * (larg - li), h + nh * (larg - li)))
        v = np.array([x, h, g]); larg += abs(g - prec[2]); P_.append(v); N_.append(np.array([nx, nh, 0.0])); U_.append((x + nx * (larg - li), h + nh * (larg - li))); C.append(P_); NN.append(N_); UV.append(U_)
    C, NN, UV = np.array(C), np.array(NN), np.array(UV); V, F_, U, No = [], [], [], []; idx = {}
    def pt(cle, v): idx.setdefault(cle, len(V)) == len(V) and V.append(v); return idx[cle]
    bomb = lambda i: 3.0 * min(1.0, C[i, 0, 0] / 120)
    for sg in (1, -1):
        def S_(i, j): return pt((i, j, sg if i < n else 0), C[i, j] * [sg, 1, 1])
        def nor(i, j): return NN[i, j] * [sg, 1, 1]
        def M_(i): return pt((i, "m"), np.array([0, C[i, 0, 1], C[i, 0, 2] - bomb(i)]))
        def pose(f, no, uv): F_.append(tuple(f if sg > 0 else f[::-1])); No.append(np.array(no if sg > 0 else no[::-1])); U.append([tuple(map(float, x)) for x in (uv if sg > 0 else uv[::-1])])
        dr = np.array([0, 0, -1.0])
        for i in range(n):
            for j in range(4): c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; pose([S_(*k_) for k_ in c], [nor(*k_) for k_ in c], [UV[k_] for k_ in c])
            f = [M_(i), S_(i, 0), S_(i + 1, 0)] + ([M_(i + 1)] if i < n - 1 else []); pose(f, [dr, nor(i, 0), nor(i + 1, 0)] + ([dr] if i < n - 1 else []), [(0, C[i, 0, 1]), UV[i, 0], UV[i + 1, 0]] + ([(0, C[i + 1, 0, 1])] if i < n - 1 else []))
    p = Piece(); p.ajoute(np.array(V), F_, U, "coque_siege")
    g0 = np.array([C[0, j] for j in range(5)]); L = np.vstack([g0[::-1], [[0, C[0, 0, 1], C[0, 0, 2] - bomb(0)]], g0 * [-1, 1, 1]]); b = Piece(); k = len(L); b.ajoute(L, [(k - 1 - i, k - 2 - i, i + 1, i) for i in range((k - 1) // 2 - 1)] + [((k - 1) // 2 + 1, (k - 1) // 2, (k - 1) // 2 - 1)], [[(1500 + L[z, 0], L[z, 2]) for z in (k - 1 - i, k - 2 - i, i + 1, i)] for i in range((k - 1) // 2 - 1)] + [[(1500 + L[z, 0], L[z, 2]) for z in ((k - 1) // 2 + 1, (k - 1) // 2, (k - 1) // 2 - 1)]], "coque_siege"); return p, No, b


'''
s=s[:a]+N+s[b:]
s=s.replace("LISERE = 12.0\n","")
open(S+"quincaillerie.py","w",encoding="utf8",newline="\n").write(s)
c=open(S+"construire.py",encoding="utf8").read(); A=c.index("    ar, de, B = Q.dos_rigide()"); B=c.index("    # chassis, bac, tiges",A)
c=c[:A]+'''    ar, na, bas = Q.dos_rigide(); MD = M_D(); dos.piece(ar, MD, "dos_ar", .55, 30); dos.lots[-1]["n"] = [x @ MD[:3, :3].T for x in na]; dos.piece(bas, MD, "dos_bas", .4)      # normales exactes de la forme
'''+c[B:]
open(S+"construire.py","w",encoding="utf8",newline="\n").write(c)
r=open(S+"relief.py",encoding="utf8").read(); assert r.count("566 - h)")==1; r=r.replace("566 - h)","545 - h)"); open(S+"relief.py","w",encoding="utf8",newline="\n").write(r)
