import sys
f = sys.argv[1]; s = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)
# semelles du longeron paralleles aux peaux
r('''    for y0, s in ((h, -1), (b, 1)): Q.append(boucle(np.stack([lar(x, y0 + s * e, d) for e, d in ((.03, .004), (.03, .95), (.11, .95), (.11, .10), (.80, .10), (.80, .004))], 1), BLANC))      # semelles : cornieres dont l'aile arriere est visible''', '''    for f, s in ((y_haut, -1), (y_bas, 1)): Q.append(boucle(np.stack([np.stack([x, f(x, a - (d if e < .2 else 0.0)) + s * (.10 + e), a - d], 1) for e, d in ((.035, .004), (.035, .95), (.115, .95), (.115, .10), (.80, .10), (.80, .004))], 1), BLANC))      # semelles : cornieres paralleles aux peaux, l'aile arriere est visible''')
# rangs plus serres autour du bord d'attaque
r("_FH, _FB = np.array([1, .80, .60, .43, .30, .20, .12, .055]), np.array([1, .75, .5, .3, .14])", "_FH, _FB = np.array([1, .84, .69, .56, .45, .355, .27, .195, .125, .06]), np.array([1, .78, .58, .40, .25, .12])")
# vis des plaques : discretes
r('vis = tete(.165, 7, .005, "vis_peinte")', 'vis = tete(.165, 7, .005, "vis_peinte", "gris_radiateur", .50, .13, "cadre_porte_gris")')
r('def tete(r, n, h, fin, croix="fond_vis", l=.62, w=.17):', 'def tete(r, n, h, fin, croix="fond_vis", l=.62, w=.17, bord=None):')
r("M = [fin] * (n + 1)", "M = [bord or fin] * n + [fin]")
# les deux peaux se rejoignent sans rainure au bord d'attaque de l'emplanture
r('''def coupe_uv(o, x, dec=400.0):''', '''def sans_rainure(o, large=.05):
    """bord d'attaque de l'emplanture : supprime le petit arrondi du bord v = 0, pour que les deux peaux se rejoignent d'un seul tenant (peinture continue sur le joint)"""
    me = o.data; IN = .0254; V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); X = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1) / IN; x = np.array([X0 + .02, X_LANG - .02]); L = PEAU.point(np.stack([-lin(X0, X_LANG, 60), np.zeros(60)], 1)); D = np.linalg.norm(X[:, None] - L[None], axis=2); d = D.min(1); k = np.nonzero((d < large) & (X[:, 0] > X0 - .005) & (X[:, 0] < X_LANG + .005))[0]
    if not len(k): return o
    u = -X[k, 0]; N0 = PEAU.normale(np.stack([u, np.zeros(len(k))], 1)); P0 = PEAU.point(np.stack([u, np.zeros(len(k))], 1)); h = ((X[k] - P0) * N0).sum(1); g = (h > -.03) & (h < -.01); k, P0 = k[g], P0[g]; X[k] = P0; V[k] = np.stack([X[k, 0], -X[k, 2], X[k, 1]], 1) * IN; nl = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get("vector", nl); nl = nl.reshape(-1, 3); me.vertices.foreach_set("co", V.ravel()); me.update(); lv = np.zeros(len(me.loops), int); me.loops.foreach_get("vertex_index", lv); haut = {int(i): n for i, n in zip(k, N0[g])}
    for f in me.polygons:
        li = range(f.loop_start, f.loop_start + f.loop_total); c = [int(lv[i]) for i in li]
        if any(i in haut for i in c) and abs(np.array([X[i] for i in c]).std(0)).max() > 0 and max(np.min(np.linalg.norm(X[i] - L, axis=1)) for i in c) < 4.0:
            n = np.cross(X[c[1]] - X[c[0]], X[c[-1]] - X[c[0]]); m = np.mean([haut[i] for i in c if i in haut], axis=0)
            if n @ m > .5 * np.linalg.norm(n):
                for i in li:
                    if int(lv[i]) in haut: w = haut[int(lv[i])]; nl[i] = (w[0], -w[2], w[1])
    me.normals_split_custom_set(nl.tolist()); me.update(); return o


def coupe_uv(o, x, dec=400.0):''')
r('''    return [dict(p=h, nom="AILE_EXTRADOS"''', '''    sans_rainure(h); sans_rainure(b)
    return [dict(p=h, nom="AILE_EXTRADOS"''')
open(f, "w", encoding="utf-8", newline="\n").write(s)
