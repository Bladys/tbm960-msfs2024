import os
f = "refonte/decoupe/compare_decoupe.py"; t = open(f, encoding="utf-8").read()
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
r('''        ok = (meilleur < 5e-5) & (Ma[j] == Mb[i]); trouve[i[ok]] = True; qui[i[ok]] = j[ok]; image[i[ok]] = im[ok]
    r = np.zeros(len(Xa), bool); r[qui[trouve]] = True; return r, trouve, image, aire(na), aire(nb)
''', '''        ok = (meilleur < 5e-5) & (Ma[j] == Mb[i]); trouve[i[ok]] = True; qui[i[ok]] = j[ok]; image[i[ok]] = im[ok]
    r = np.zeros(len(Xa), bool); r[qui[trouve]] = True; return r, trouve, image, aire(na), aire(nb)


def diagonales(Xb, Xa):
    """les triangles Xb sont-ils dans la surface des triangles Xa ? Une face a plusieurs cotes peut etre coupee autrement : memes points, autres diagonales. Rend l'ecart au plus, en mm"""
    if not len(Xb) or not len(Xa): return 0.0 if not len(Xb) else 1e9
    p = np.array([(i, j, 8 - i - j) for i in range(9) for j in range(9 - i)], float) / 8; P = np.einsum("kj,tjc->tkc", p, Xb).reshape(-1, 3); m = np.full(len(P), 1e9)
    for A in Xa:
        u, v = A[1] - A[0], A[2] - A[0]; n = np.cross(u, v); l = np.linalg.norm(n)
        if l < 1e-12: continue
        n /= l; w = P - A[0]; h = w @ n; uu, uv, vv = u @ u, u @ v, v @ v; de = uu * vv - uv * uv; s, t = (vv * (w @ u) - uv * (w @ v)) / de, (uu * (w @ v) - uv * (w @ u)) / de; m = np.minimum(m, np.where((s > -1e-3) & (t > -1e-3) & (s + t < 1.001), np.abs(h), 1e9))
    return float(m.max() * 1000)
''')
r('Xa, Ua, Ma, Na = a; Xb, Ub, Mb, Nb = b;', 'Xa, Ua, Ma, Na = a[:4]; Xb, Ub, Mb, Nb = b[:4];')
i = t.index("        dit(not (~t & gros).any()"); j = t.index("        np.savez_compressed(os.path.join(ICI"); print(t[t.rindex("\n", 0, i - 1):i])
t = t[:i] + '''        autres = [(n, diagonales(sb[0][~t & gros & (sb[3] == n)], sa[0][~r & (sa[3] == n)])) for n in sorted(set(sb[3][~t & gros].tolist()))]; pire_ = max([e for _, e in autres], default=0.0)
        dit(pire_ < .05, "niveau 0 : %d triangles sur %d retrouves un a un dans l'ancien modele (meme place, meme cote, meme matiere)%s" % (t.sum(), len(t), "" if t.all() else " ; %d autres sont dans la meme surface a %.3f mm pres, coupee par d'autres diagonales : %s" % ((~t).sum(), pire_, court({n for n, _ in autres}))))
        im = np.where(np.isin(sb[2], list(avec_image)), im, 0); dit((im[t] > 1e-4).sum() <= 2, "niveau 0 : meme place dans l'image pour les matieres qui en ont une, %d triangles a plus de 1/10000 (au plus %.5f)" % ((im[t] > 1e-4).sum(), im[t].max())); print("      faces de l'ancien modele laissees : %d triangles, %.2f m2 ; par noeud : %s" % ((~r).sum(), Aa[~r].sum(), ", ".join("%s %d" % (n, k) for n, k in sorted(((n, int((~r & (sa[3] == n)).sum())) for n in set(sa[3].tolist())), key=lambda x: -x[1])[:12])))
''' + t[j:]
open(f, "w", encoding="utf-8", newline="\n").write(t)
