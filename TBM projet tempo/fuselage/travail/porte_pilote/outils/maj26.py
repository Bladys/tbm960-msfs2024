def ouvre(n): return open("blocs/" + n, encoding="utf-8").read()
def ferme(n, t): open("blocs/" + n, "w", encoding="utf-8", newline="\n").write(t)
def rem(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:100]); return t.replace(a, b)
# ---------------------------------------------------------------- 60 : la garniture ne porte plus que l'ouverture ; la poignee est une piece nette rapportee dessus
t = ouvre("60_champs.py")
i0 = t.index("Q_HP = (-.25"); i1 = t.index("FENTE_AIR = np.array(")
t = t[:i0] + '''# poignee de maintien, dans son repere : q le long du montant oblique, v en travers, d sous la peau [O] figure du manuel [M] t980_pilote_z, hahf_pilote, n960dh_pilote
D_HP = 1.86                                                                          # son bord libre, sous la peau : croise entre les trois photos (d -1,8 a -1,95)
R_HP = [(-1.86, .34), (-2.10, .25), (-2.35, .155), (-2.60, .075), (-2.85, .035), (-3.10, .0)]                    # relief sur la paroi, du bord libre a l'arete de la face
OUV_HP = np.array([(-.17, -1.93), (-.15, -1.83), (-.09, -1.70), (.05, -1.57), (.30, -1.45), (.70, -1.36), (1.2, -1.32), (1.8, -1.32), (2.3, -1.34), (2.65, -1.39), (2.87, -1.49), (2.97, -1.63), (3.0, -1.78), (3.0, -1.93)])          # bord (q, d) de l'ouverture en amande ou passent les doigts, du haut au bas [M] trois photos
V_HP = -3.5                                                                          # rien au-dela en travers du montant : c'est l'autre cote de la glace
_t = np.gradient(OUV_HP, axis=0); _t /= np.linalg.norm(_t, axis=1, keepdims=True); OUV_N = np.stack([-_t[:, 1], _t[:, 0]], 1); OUV_N *= np.sign(((OUV_HP - [1.4, -1.75]) * OUV_N).sum(1))[:, None]          # vers l'exterieur de l'ouverture
_OUV = C._polygone([tuple(p) for p in np.r_[OUV_HP + OUV_N * np.minimum(.045, .012 * np.arange(len(OUV_HP)))[:, None], [(3.0, -1.95), (-.17, -1.95)]]])


''' + t[i1:]
i0 = t.index("def f_poignee(P, r, p):"); i1 = t.index("def f_haut(P, nu=0):")
t = t[:i0] + '''def f_ouv(P, r, p):
    """ouverture en amande sous le bord de la poignee de maintien ; p : distance a la paroi"""
    q, v = qv(P); return np.maximum(np.maximum(_OUV(np.stack([q, r[2]], 1)), V_HP - v), -p - .30)


''' + t[i1:]
t = rem(t, "g, h = f_poignee(P, r, q); f = i2(f, g, np.clip(", "h = f_ouv(P, r, q); f = i2(f, q, np.clip(")
i0 = t.index("def normale_paroi(P, poignee=False):"); i1 = t.index("def normales_(o, angle=34.0, apres=None):")
t = t[:i0] + '''def normale_paroi(P):
    """normale d'une paroi droite, du bord libre a l'arete de la face, en haut et le long du pan oblique ; et part de ces deux cotes en chaque point"""
    r = REL(P); q, d = r[:2].T, r[2]; n = len(d); t = np.stack([(q - S5[i]) @ T5[i] for i in range(5)], 1); dl = r[12]; p, W_ = tranche5(q, *(lambda e, R: (np.stack([e(i, t[:, i])[0] for i in range(5)], 1), [np.stack([e(i, np.full(n, v))[0] for i in range(5)], 1) for v in (-99.0, 99.0)], R))(*cotes5(d, dl, 2)))
    s = sum(W_[:, i] * (np.interp(t[:, i], TP[i][:, 0], TP[i][:, 2]) - LP[i]) / (3.30 + dl - FAC) for i in range(5)); b = _REL[0].lit2(_REL[0].t2, q).astype(float); m = W_ @ N5; return _n2(-m[:, :1] * b[:, 6:9] - m[:, 1:] * b[:, 9:12] - s[:, None] * b[:, 3:6]), W_[:, 2] + W_[:, 3]


def redresse(o, N_):
    """remplace, sur la paroi du haut et du pan oblique, les normales N_ (une par coin de face) par celles d'une paroi droite"""
    me = o.data; m = len(me.loops); F_ = np.empty(m, np.int32); me.loops.foreach_get("vertex_index", F_); F_ = F_.reshape(-1, 3); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); R = VERS_BLENDER[:3, :3]; V = (V.reshape(-1, 3) / IN) @ R; N_ = (N_ @ R).reshape(-1, 3, 3)
    r = REL(V); sur = np.abs(paroi(r)) < .02; I = np.full(len(V), -1); I[sur] = np.arange(sur.sum()); A, z = normale_paroi(V[sur]); z = z * (r[2] < r[12] - .02)[sur]; f = np.abs(paroi(REL(V[F_].mean(1)))) < .08
    for c in range(3): j = I[F_[:, c]]; u = np.nonzero(f & (j >= 0))[0]; j = j[u]; u, j = (lambda g: (u[g], j[g]))((N_[u, c] * A[j]).sum(1) > .70); N_[u, c] = _n2(N_[u, c] * (1 - z[j, None]) + A[j] * z[j, None])
    return N_.reshape(-1, 3) @ R.T


''' + t[i1:]
t = rem(t, "(nu, lambda P: (lambda r: f_poignee(P, r, paroi(r))[1])(REL(P)), 0)", "(nu, lambda P: (lambda r: f_ouv(P, r, paroi(r)))(REL(P)), 0)")
t = rem(t, "tri=(5000, 4750, 1650)", "tri=(4650, 4750, 1650)")
t = rem(t, "Garniture claire du haut de la porte, moulée autour de la glace, avec la poignée de maintien", "Garniture claire du haut de la porte, moulée autour de la glace")
ferme("60_champs.py", t)
# ---------------------------------------------------------------- 70 : poignee, bague et fond de son ouverture, moulure du bord plus rasante
t = ouvre("70_details.py")
t = rem(t, "    for u, c in ((-.21, -.09), (-.13, .015), (-.03, .019), (.025, .012), (.045, -.02), (.045, -.12), (-.10, -.14)): ", "    for u, c in ((-.42, -.07), (-.17, .007), (-.03, .017), (.025, .011), (.045, -.02), (.045, -.12), (-.10, -.16)): ")
i0 = t.index("    def hp(q, d, c, k=0.0):"); i1 = t.index('    return dict(p=X.lisse(p, 55), nom="PP_BORDS_EMBRASURE"')
t = t[:i0] + "    p = p + poignee_maintien()\n" + t[i1:]
i0 = t.index("PLAC = (-129.76, -120.34)")
t = t[:i0] + '''def poignee_maintien():
    """poignee de maintien : le montant oblique s'epaissit devant la paroi, avec une rampe en haut, un bord libre rond et un bout franc en bas ; sous le bord, bague et fond noir de l'ouverture en amande"""
    def hp(q, d, c):
        """point a la profondeur d, decale de c de la paroi vers la glace ; q : abscisse, ou fonction de v"""
        f = q if callable(q) else lambda v: q + 0 * v; v = np.arange(-1.9, 1.5, .05); X_ = np.array([pt_qvd(float(a), b, d) for a, b in zip(f(v), v)]); g = paroi(REL(X_)) - c; i = max(int((g <= 0).argmax()), 1); s = float(v[i - 1] + .05 * g[i - 1] / (g[i - 1] - g[i])); return pt_qvd(float(f(s)), s, d)
    G = []; rr = np.array(R_HP)[::-1]; dl = -D_HP
    for q0, c in ((-.52, 0), (-.25, 0), (.10, 0), (.50, 0), (.78, -.004), (.95, 0), (1.5, 0), (2.1, 0), (2.7, 0), (3.3, 0), (3.9, 0), (4.40, 0), (4.50, -.014), (4.54, -.05), (4.55, None)):          # stations : les lignes du haut et du bas sont penchees en travers du montant
        w = float(lisse_(q0, 1.2, 3.8)); f = lambda v: q0 + np.clip(v + 1.1, 0, 1.2) * (1 - w) + .777 * (v + .85) * w; m = float(np.clip(.882 * (q0 + .25), -.4, 1.0)); da = float(REL(hp(f, -3.05, 0.0)[None])[10, 0]) + .12; S_ = [(da - .03, -.06)]
        for d, e in [(da + (dl - .08 - da) * u, 0.0) for u in (.03, .22, .42, .62, .82, 1.0)] + [(dl - .040, -.0107), (dl - .011, -.04), (dl, -.08)]: S_.append((d, -.06 if c is None else m * float(np.interp(d, rr[:, 0], rr[:, 1])) + e + c))
        G.append([hp(f, d, e) for d, e in S_ + [(dl, -.066), (-2.3, -.075)]])
    p = coque(np.array(G), "garniture_claire"); k = np.interp(np.arange(len(OUV_HP)), [0, 1, 3, 5], [.0, .3, .8, 1.0]); G = []
    for (q, d), n, a in zip(OUV_HP, OUV_N, k): G.append([hp(q + x * n[0], d + x * n[1], z) for x, z in ((0, -.066), (0, .030 * a - .022), (.014 * a, .042 * a - .022), (.05 * a, .040 * a - .022), (.10 * a + .004, -.022), (.05, -.066))])
    p = p + coque(np.array(G), "garniture_claire"); i = OUV_HP[:, 0]; h = [(q, float(np.interp(q, i[:11], OUV_HP[:11, 1])) + .06) for q in np.linspace(-.12, 3.02, 8)]; return p + coque(np.array([[hp(q, d, c) for d, c in ((e, -.050), (-1.99, -.050), (-1.99, -.070), (e, -.070))] for q, e in h]), "noir_mat")


''' + t[i0:]
t = rem(t, "ref=\"[M] t980_pilote_z [P] poignee_porte_pilote, n964bl_46_pilote\", libelle=\"Bord de l'embrasure de la glace, fente d'air courbe du montant avant et fente de la poignée de maintien\"", "ref=\"[M] t980_pilote_z, hahf_pilote, n960dh_pilote [P] poignee_porte_pilote, n964bl_46_pilote\", libelle=\"Bord de l'embrasure de la glace, fente d'air courbe du montant avant, poignée de maintien du montant oblique et son ouverture\"")
ferme("70_details.py", t); print("ok")
