from rempl import rempl
rempl("60_champs.py", [
 ("_FPO = C._polygone([(-.14, -2.0), (3.20, -2.0), (3.20, -.05), (-.14, -.05)])                 # fente entre le bord de la poignee et l'embrasure : (q, v), entre 1,74 et 1,91 in sous la peau [M] t980_pilote_z",
  '''_FPO = C._polygone([(-.20, -2.0), (3.25, -2.0), (3.25, -.05), (-.20, -.05)])                 # fente entre le bord de la poignee et l'embrasure : (q, v), entre 1,66 et 1,82 in sous la peau [M] t980_pilote_z
FENTE_AIR = np.array([(23.72, 13.11, -118.03), (23.82, 12.82, -117.96), (23.94, 12.37, -118.00), (24.0, 11.92, -118.23), (24.04, 11.52, -118.59), (24.11, 11.09, -118.94), (24.2, 10.74, -119.23), (24.2, 10.47, -119.57)])          # fente courbe du montant avant de l'embrasure [M] t980_pilote_z [P] poignee_porte_pilote, n964bl_46_pilote


def paroi(r):
    """distance signee a la paroi de l'embrasure, positive du cote de la glace"""
    return (r[12] + r[9] * (-2.6 - r[2]) - r[4]) / np.sqrt(1 + r[9] ** 2)


def fente_air(P, q, l=.095, prof=.17):
    """evidement de la fente courbe : largeur 2 l autour de sa ligne, prof sous la paroi"""
    f = np.full(len(P), 9.0); k = np.nonzero(np.abs(P - [24.0, 11.8, -118.6]).max(1) < 1.8)[0]
    if len(k):
        A, E = FENTE_AIR[:-1], np.diff(FENTE_AIR, axis=0); d2 = np.full(len(k), 99.0)
        for a, e in zip(A, E): t = np.clip(((P[k] - a) @ e) / (e @ e), 0, 1); d2 = np.minimum(d2, ((P[k] - a - t[:, None] * e) ** 2).sum(1))
        f[k] = np.maximum(np.sqrt(np.maximum(d2 - q[k] ** 2, 0)) - l, -prof - q[k])
    return f'''),
 ("np.abs(d + 1.825) - .085)", "np.abs(d + 1.745) - .08)"),
 ("q = (wi + pw * (-2.6 - d) - w) / np.sqrt(1 + pw * pw)", "q = paroi(r)"),
 ("f = i2(u2(f, g, .16), -h, .02); f = i2(np.maximum(f, dos), .0175 - vers_clair(P, r), .05)", "f = i2(i2(u2(f, g, .16), -h, .02), -fente_air(P, q), .02); f = i2(np.maximum(f, dos), .0175 - vers_clair(P, r), .05)")])
rempl("70_details.py", [
 # plaque du marchepied : bouts fermes
 ("somme([revolution([(r * math.sin(v * RAD) * .95, r * math.cos(v * RAD) * .99) for v in range(0, 91, 18)], 12,", "somme([revolution([(-.03, 0), (-.03, r * .90)] + [(r * math.sin(v * RAD) * .95, r * math.cos(v * RAD) * .99) for v in range(0, 91, 18)], 12,"),
 # vis ovale debout pres du cordon, petite attache, piece claire du coin bas avant
 ('''b = MV.CORDON[1]; s = abs_ex(b); Mb = rep_peau(au([s], -1.57)[0], float(d_bride(s)), dedans=True)[0]; fe = fe + revolution([(-.02, .24), (.03, .24), (.05, .15), (.17, .14), (.19, .10), (.19, 0)], 14, "visserie", seuil=40).T(Mb)''',
  '''pb = lambda s, e: rep_peau(au([s], e)[0], float(d_bride(s)), dedans=True)[0]; fe = fe + X.bloc(X.enveloppe([(0, -.075, .15), (0, .075, .15)], 14), -.02, .12, .04, "visserie").T(pb(110.62, -1.66)) + revolution([(-.02, .17), (.04, .17), (.07, .13), (.07, 0)], 12, "visserie", seuil=40).T(pb(110.42, -1.05)) + X.bloc(X.rect(.50, .42, .10, pas=45), -.02, .10, .03, "plastique_blanc").T(pb(4.87, -.61))'''),
 ("L.append(coutures()); L.append(grille_desembuage()); return L", "L.append(coutures()); L.append(placard_limites()); return L")])
t = open("blocs/70_details.py", encoding="utf8").read(); i = t.index("    A, B_ = [], []                                                                   # fente de la poignee de maintien, face au vitrage"); j = t.index("def details_cadre():")
t = t[:i] + '''    A, B_ = [], []                                                                   # fond noir de la fente de la poignee de maintien, face au vitrage
    for q in np.linspace(-.18, 3.23, 5):
        a, y = -129.2 + .809 * q - .588 * .28, 22.2 - .588 * q - .809 * .28; x = np.arange(17.0, 26.0, .01); r = REL(np.stack([x, np.full(len(x), y), np.full(len(x), a)], 1)); i, j = np.abs(r[2] + 1.835).argmin(), np.abs(r[2] + 1.655).argmin(); A.append((x[i], y, a)); B_.append((x[j], y, a))
    m = m + ru(np.array(A), np.array(B_), "noir_mat"); h = np.eye(3) * .05; n = np.stack([paroi(REL(FENTE_AIR + v)) - paroi(REL(FENTE_AIR - v)) for v in h], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); b = np.cross(n, np.gradient(FENTE_AIR, axis=0)); b *= .10 / np.linalg.norm(b, axis=1, keepdims=True)
    m = m + ru(FENTE_AIR - .155 * n + b, FENTE_AIR - .155 * n - b, "noir_mat")          # fond noir de la fente courbe du montant avant
    return dict(p=m, nom="PP_COUTURES", os_=PP, atlas="C", densite=1.6, niv=1, ouvert=1, eclate=(-15, 0, 0), ref="[M] t980_pilote_z, hls_vyb [P] poignee_porte_pilote", libelle="Couture contrastée de l'accoudoir, rainure du panneau avant, fonds noirs de la fente de la poignée de maintien et de la fente d'air")


def placard_limites():
    """plaque des limites d'emploi, sur la pente entre la glace et la crete de l'appui : tole mince a coins ronds [O] manuel, placard 1 : sous la glace avant gauche [M] bouts releves sur t980_pilote_z [P] poignee_porte_pilote, n964bl_46_pilote"""
    A0, A1 = -129.35, -119.85; V = np.r_[V0, V0[:1]]; Y = K.point(V)[:, 1]
    def bas(a): return min(((Y[i] + (Y[i + 1] - Y[i]) * t, V[i, 0] + (V[i + 1, 0] - V[i, 0]) * t) for i in range(len(V) - 1) if (V[i, 1] - a) * (V[i + 1, 1] - a) <= 0 and V[i, 1] != V[i + 1, 1] for t in [(a - V[i, 1]) / (V[i + 1, 1] - V[i, 1])]))[1]
    u0, u1 = bas(-129.0), bas(-121.2); g = _n([u1 - u0, 7.8]); w = np.array([-g[1], g[0]]); lg = (A1 - A0) / g[1]; ha = 1.76; R_ = .24                         # la plaque suit le bord bas de la glace, droit
    ts = np.r_[0, .07, R_, np.linspace(R_, lg - R_, 8)[1:-1], lg - R_, lg - .07, lg]; re = np.r_[R_, .07, 0, np.zeros(6), 0, .07, R_] / ha; S_ = []
    for t, c in zip(ts, re):
        a = A0 + t * g[1]; q = np.array([u0 + (a + 129.0) * g[0] / g[1], a]); hd = -1.485 - .13 * lisse_(a, -121.6, -119.9); P = K.point(np.r_[[q - .24 * w], [q + .80 * w]], np.array([hd, -2.895])); S_.append((P[0] + (P[1] - P[0]) * c, P[1] + (P[0] - P[1]) * c))
    S_ = np.array(S_); m, k = S_[:, 0], S_[:, 1]; n = np.cross(k[6] - m[6], m[9] - m[3]); n = _n(n); n = n if n[0] < 0 else -n; p = coque(np.stack([k, k + .02 * n, m + .02 * n, m], 1), "plaque_alu"); o = (m[6] + k[6]) / 2 * 0 + (m[2] + k[2] + m[-3] + k[-3]) / 4 + .4 * n; x = _n(k[-3] - k[2] + m[-3] - m[2])
    DECORS.append(dict(nom="pp_limites", sur="PP_PLACARD", o=tuple(o), n=tuple(n), x=tuple(_n(x - (x @ n) * n)), l=DE.TAILLES["pp_limites"][0], h=DE.TAILLES["pp_limites"][1], forme="rect", libelle="Placard des limites d'emploi : vitesses, masses, centrage, facteurs de charge", ref="[O] manuel, section 2.9, placard 1"))
    return dict(p=p, nom="PP_PLACARD", os_=PP, atlas="C", densite=1.0, eclate=(-10, 3, 0), ref="[O] manuel, placard 1 [M] t980_pilote_z [P] poignee_porte_pilote", libelle="Plaque des limites d'emploi, sur l'appui sous la glace du pilote")


''' + t[j:]
t = t.replace('''            DECORS.append(dict(nom="%s_%d" % (A["nom"], i + 1), sur="PP_GARNITURE_BAS"''', '''            DECORS.append(dict(nom="%s_%d" % (A["nom"], i + 1), sur="PP_GARNITURE_BAS"''')
a = '''ref="[O] planche 088 [M]"))
    return []'''
assert t.count(a) == 1
t = t.replace(a, '''ref="[O] planche 088 [M]"))
    l, h = DE.TAILLES["pp_hold_pointe"]; DECORS.append(dict(nom="pp_hold_pointe", sur="PP_BAGUE_BOUTON", o=(MV.BOUTON[0] - .6, MV.BOUTON[1] + .985 - h / 2, MV.BOUTON[2]), n=(-1.0, 0, 0), x=(0, 0, 1.0), l=l, h=h, forme="rect", libelle="Pointe rouge de l'étiquette HOLD TO UNLOCK, vers le bouton", ref="[O] planche 088 [P] poignee_porte_pilote"))
    return []''')
compile(t, "70", "exec"); open("blocs/70_details.py", "w", encoding="utf8", newline="\n").write(t); print("ok")
