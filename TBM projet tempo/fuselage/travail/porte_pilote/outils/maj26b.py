def ouvre(n): return open("blocs/" + n, encoding="utf-8").read()
def ferme(n, t): open("blocs/" + n, "w", encoding="utf-8", newline="\n").write(t)
def rem(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:100]); return t.replace(a, b)
t = ouvre("60_champs.py")
t = rem(t, "R_HP = [(-1.86, .34), (-2.10, .25), (-2.35, .155), (-2.60, .075), (-2.85, .035), (-3.10, .0)]", "R_HP = [(-1.86, .34), (-2.10, .25), (-2.35, .16), (-2.60, .085), (-2.85, .05), (-3.10, .03)]")
t = rem(t, "def coule_(f, lo, hi, nom, tri, fin, cachee, L, pas=.075, part=.09):", '''def conge_paroi(P):
    """points de la paroi dans les conges serres de l'embrasure, que la reduction doit moins toucher"""
    r = REL(P); k = np.nonzero((r[2] > -2.7) & (np.abs(r[4]) < 2.2))[0]; m = np.zeros(len(P), bool); k = k[np.abs(paroi(r[:, k])) < .04] if len(k) else k
    if len(k): s = np.concatenate([LV0[((g[:, None] - CV0) ** 2).sum(2).argmin(1)] for g in np.array_split(r[:2, k].T, 1 + len(k) // 4000)]); m[k] = ((s > 21.8) & (s < 26.4)) | (s > 62.8) | (s < 3.2)
    return m


def coule_(f, lo, hi, nom, tri, fin, cachee, L, pas=.075, part=.09, soin=None):''')
t = rem(t, "    def passe(libre, but):\n", "    def passe(libre, but, soin=None):\n")
t = rem(t, "        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 =", "        if soin is not None: g = o.vertex_groups.new(name=\"w\"); g.add(np.nonzero(~soin)[0].tolist(), 1.0, \"REPLACE\"); g.add(np.nonzero(soin)[0].tolist(), .5, \"REPLACE\"); d.vertex_group = \"w\"; d.vertex_group_factor = .03\n        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 =")
t = rem(t, "n1 = len(o.data.polygons); passe(None, tri); me = o.data", "n1 = len(o.data.polygons); passe(None, tri, soin(lit()[0]) if soin else None); me = o.data")
t = rem(t, "cache_haut, vives(f_haut, 1)), 50.0, redresse)", "cache_haut, vives(f_haut, 1), soin=conge_paroi), 50.0, redresse)")
ferme("60_champs.py", t)
t = ouvre("70_details.py")
i0 = t.index("    for q0, c in ((-.52, 0), (-.25, 0)"); i1 = t.index("    p = coque(np.array(G), \"garniture_claire\"); k = np.interp(np.arange(len(OUV_HP))")
t = t[:i0] + '''    for q0, c in ((-.262, None), (-.25, 0), (.10, 0), (.50, 0), (.78, -.004), (.95, 0), (1.5, 0), (2.1, 0), (2.7, 0), (3.3, 0), (3.9, 0), (4.40, 0), (4.50, -.014), (4.54, -.05), (4.55, None)):          # stations : les lignes du haut et du bas sont penchees en travers du montant
        w = float(lisse_(q0, 1.2, 3.8)); f = lambda v: q0 + np.clip(v + 1.1, 0, 1.2) * (1 - w) + .777 * (v + .85) * w; m = float(np.clip(.15 + .752 * (q0 + .25), .15, 1.0)); da = float(REL(hp(f, -3.05, 0.0)[None])[10, 0]) + .12; S_ = [(da - .02, -.06)]
        for d, e in [(da + (dl - .08 - da) * u, 0.0) for u in (0, .20, .41, .62, .82, 1.0)] + [(dl - .040, -.0107), (dl - .011, -.04), (dl, -.08)]: k = float(np.interp(d, rr[:, 0], rr[:, 1])); S_.append((d, -.06 if c is None else max(m * k, min(.045, k)) + e + c))
        G.append([hp(f, d, e) for d, e in S_ + [(dl, -.066), (-2.3, -.075)]])
''' + t[i1:]
t = rem(t, "    p = p + coque(np.array(G), \"garniture_claire\"); i = OUV_HP[:, 0];", "    p = p + coque(np.array(G)[::-1], \"garniture_claire\"); i = OUV_HP[:, 0];")
ferme("70_details.py", t); print("ok")
