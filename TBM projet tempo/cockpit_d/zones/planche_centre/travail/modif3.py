import os
S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src/"
def change(f, L):
    t = open(S + f, encoding="utf-8").read()
    for a, b in L:
        assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, b)
    open(S + f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(S + f + ".neuf", S + f); print(f, len(L), "changements")
change("bandeau.py", [
('''    """Ferme le bout d'un bourrelet ouvert : section S (5 points, du pied dehors au pied dedans)."""
    S = np.asarray(S, float); o = p.ilot(); L = [(0, 1, 3, 4), (1, 2, 3)]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]; w = {i: (o + (0, 0, .4, .8, .8)[i], (0, 2.4, 2.8, 2.4, 0)[i]) for i in range(5)}
''', '''    """Ferme le bout d'un bourrelet ouvert : section S, du pied dehors au pied dedans (5 points dans la forme basse)."""
    S = np.asarray(S, float); o = p.ilot(); m = len(S); L = [(0, 1, 3, 4), (1, 2, 3)] if m == 5 else [(0, i, i + 1) for i in range(1, m - 1)]; d = np.linalg.norm(S[:, :2] - S[0, :2], axis=1); w = [(o + a, float(z)) for a, z in zip(d, S[:, 2])]
'''),
('S = [A[i] for i in ((0, 1, 2, 3, 4) if not H else (0, 1, 7, 13, 14))]; _bout(p, [a[0] for a in S], F, True); _bout(p, [a[-1] for a in S], F, False)', '_bout(p, [a[0] for a in A], F, True); _bout(p, [a[-1] for a in A], F, False)'),
('''        for i, deb in ((0, True), (-1, False)):
            S = [a[i] for a in ([A[0], A[1], A[2], A[3], A[4]] if not H else [A[0], A[3], A[7], A[12], A[13]])]; _bout(p, S, F, deb)
''', '''        for i, deb in ((0, True), (-1, False)): _bout(p, [a[i] for a in A], F, deb)
'''),
('''def _entaille(t, r, e, rho=4.2, k=3):
    """Rayon a l'angle t d'un cylindre de rayon r entame par k gouges de rayon rho dont le fond est a e de l'axe."""
''', '''def _entaille(t, r, e, rho=4.2, k=3, doux_=0.0):
    """Rayon a l'angle t d'un cylindre de rayon r entame par k gouges de rayon rho dont le fond est a e de l'axe. doux_ : arete adoucie (forme haute)."""
'''),
('    return min(r, max(c * math.cos(d) - math.sqrt(rho * rho - s * s), .5))\n', '    q = max(c * math.cos(d) - math.sqrt(rho * rho - s * s), .5); return min(r, q) - (max(doux_ - abs(r - q), 0) ** 2 / (4 * doux_) if doux_ else 0)\n'),
('return _entaille(t, r, fond(min(z, h)) - x)', 'return _entaille(t, r, fond(min(z, h)) - x, doux_=.5 if H else 0.0)'),
('n = (180 if hdg else 240 if alt else 112) if H else (36 if hdg else 40 if alt else 32)', 'n = (240 if hdg else 240 if alt else 112) if H else (60 if hdg else 40 if alt else 32)'),
('list(np.linspace(4.0, h - c, 26)) if hdg', 'list(np.linspace(4.0, h - c, 34)) if hdg'),
('(5.45, h, 0), (5.45, 11.0, 0)] if not H', '(5.45, h, 0), (5.45, 11.0, 0), (3.4, 11.0, 0)] if not H'),
('(5.45, h - .2, 0), (5.45, 11.0, 0)]\n', '(5.45, h - .2, 0), (5.45, 11.0, 0), (3.4, 11.0, 0)]\n'),
])
