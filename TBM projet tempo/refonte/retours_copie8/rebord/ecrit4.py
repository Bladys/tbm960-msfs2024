S="refonte/porte6/src/pieces6_prise.py"; t=open(S,encoding="utf-8",newline="").read(); nl="\r\n" if "\r\n" in t[:4000] else "\n"; i=t.index("def verre6():"); j=t.index("def _droit(q):")
new='''R_COIN = (1.5, 1.3)                                                                 # arrondis (pouces) du joint interieur : coin avant, coin arriere


def verre6():
    """bord de la glace vu de la cabine : la glace elle-meme (exterieur, inchangee) est bombee de 18 mm en bas, le joint du vrai 960 y est droit (N964BL, p14) ; le joint interieur monte donc de 11 mm au plus aux deux coins et ne garde que 5 mm de fleche. Droite, puis arc tangent a la glace dans chaque coin."""
    v = K.verre("vitre_porte"); q0 = v.q; n = len(q0); y0 = K.exterieur(q0, 12.0)[:, 1]; Z = np.stack([q0[:, 1], y0], 1); pt = lambda a: 12.62 - .178 * (a + 130); cs = 1 / math.hypot(1, .178); g = lambda p: (p[1] - pt(p[0])) * cs          # g : hauteur au-dessus de la droite
    bas = (y0 < 17.5) & (Z[:, 0] > -146) & (Z[:, 0] < -116.5); r = Z.copy(); t = .13; k = np.flatnonzero(bas & (y0 < 15.5)); L = pt(Z[k, 0]); r[k, 1] = t * np.logaddexp(y0[k] / t, L / t); T = _u(np.roll(Z, -1, 0) - np.roll(Z, 1, 0)); D = np.stack([-T[:, 1], T[:, 0]], 1); D *= np.sign(((Z.mean(0) - Z) * D).sum(1).mean())
    for R, av in ((R_COIN[0], True), (R_COIN[1], False)):
        z = np.flatnonzero(bas & ((Z[:, 0] > -121.5) if av else (Z[:, 0] < -140.2))); c = Z[z] + D[z] * R; e = np.array([g(p) for p in c]) - R; m = np.flatnonzero(np.sign(e[1:]) != np.sign(e[:-1])); m = m[np.argmax(Z[z[m], 1])]; f = e[m] / (e[m] - e[m + 1]); C = c[m] * (1 - f) + c[m + 1] * f; p1 = Z[z[m]] * (1 - f) + Z[z[m + 1]] * f; p0 = C - R * np.array([.178, 1.0]) * cs          # contacts avec la glace et avec la droite
        a0, a1 = sorted((p0[0], p1[0])); s = [i for i in z if (Z[i, 1] < p1[1] and (Z[i, 0] > p0[0] if av else Z[i, 0] < p0[0]))]; w0, w1 = (math.atan2(*(p - C)[::-1]) for p in (p0, p1)); w1 = w0 + (w1 - w0 + math.pi) % (2 * math.pi) - math.pi; s = np.array(s); s = s if len(s) < 2 or s.max() - s.min() < n / 2 else np.sort((s + n // 2) % n) - n // 2; d = np.linalg.norm(Z[s] - p0, axis=1); o = s if d[0] < d[-1] else s[::-1]; w = w0 + (w1 - w0) * (np.arange(len(o)) + .5) / len(o); r[o] = C + R * np.stack([np.cos(w), np.sin(w)], 1)
    k = np.flatnonzero(np.abs(r - Z).sum(1) > 1e-5); q = q0.copy(); q[k, 1] = r[k, 0]; s = q[k, 0].copy(); f = lambda s: K.exterieur(np.stack([s, q[k, 1]], 1), 12.0)[:, 1]
    for _ in range(10): y = f(s); s -= np.clip((y - r[k, 1]) / (f(s + .02) - y) * .02, -.5, .5)
    q[k, 0] = s; return Courbe(q, True, "verre_vitre_porte6")


'''.replace("\n",nl)
open(S,"w",encoding="utf-8",newline="").write(t[:i]+new+t[j:])
