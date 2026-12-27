import os, sys
f = os.path.join(sys.argv[1], "mouv_aile_mecavolet.py"); s = open(f, encoding="utf8").read()
def rem(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
rem("N_SECTION = 28                                                                       # segments d'une section, moitie de chaque cote de la quille",
    "N_SECTION = 32                                                                       # segments d'une section, moitie de chaque cote de la quille")
i = s.index("POUPE_V = dict("); j = s.index("D_MOBILE = dict(")
s = s[:i] + '''POUPE = dict(C=(.5, .5, 0.0), I=(.3, .55, 8.0), E=(.4, .4, 0.0))                      # section au ras de l'arete : amincissement vers le bas du cote fuselage, du cote bout d'aile, et devers de l'arete vers le fuselage (mm, en bas) [M] N2PD : la facette claire de l'arete passe de 11,5 a 4,6 mm (C), de 16 a 9 (E), de 14 a presque rien (I)
''' + s[j:]
rem("    return np.concatenate([R[0], R[1][1:]]) / (w, p)", '''    S = []      # deux niveaux de plus pres de la base : arrondi du coin haut de la poupe et petite levre
    for A, sg in ((R[0] / (w, p), 1), (R[1][::-1] / (w, p), -1)): z = np.array([.035, .095]); S.append(np.concatenate([A[:1], np.stack([np.interp(z, A[:, 1], A[:, 0]), z], 1), A[1:]])); S[-1] = S[-1][np.argsort(S[-1][:, 1], kind="stable")][::sg]
    return np.concatenate([S[0], S[1][1:]])''')
rem("for A, m in ((X[:j + 1], N_SECTION // 2), (X[j:], N_SECTION - N_SECTION // 2)):", "for A, m in ((X[:j + 1], N_SECTION // 2 - 2), (X[j:], N_SECTION // 2 - 2)):")
rem('''        if k == "E": t = np.where(aa >= .98, tr, np.minimum(t, tr))
        if k in POUPE_V: z = np.clip(1 - dl / 60, 0, 1); v = (aa - a[jq]) / (1 - a[jq]); v = np.where(np.arange(m) > jq, v * (1 - z) + np.interp(bb, *POUPE_V[k]) * z, v); t = (tl + tr) / 2 + (a[jq] + (1 - a[jq]) * v) * (tr - tl) / 2
''', '''        q0, q1, dv = POUPE[k]; z = np.clip(1 - dl / 70, 0, 1); z = z * z * (3 - 2 * z); prof = 1 - 8.0 / ((hh - he) * 1.05); v = np.sqrt(np.clip(1 - (np.clip(bb - prof, 0, 1) / (1 - prof)) ** 2, 0, 1)); cote = np.sign(np.arange(m) - jq); v = v * (1 - np.where(cote < 0, q0, q1) * bb ** 1.3); t = np.where(np.minimum(dl, 999) < 70, (tl + tr) / 2 + (aa * (1 - z) + cote * v * z) * (tr - tl) / 2 - dv * bb * z, t)      # vers l'arete la section devient une lame a bas rond
        if k == "E": t = np.where((aa >= .98) & (dl >= 90), tr, np.minimum(t, tr))
''')
open(f, "w", encoding="utf8", newline="\n").write(s); print("ok")
