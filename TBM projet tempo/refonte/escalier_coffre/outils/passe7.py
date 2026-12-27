# passe 7 (une seule fois) : plaque EPS dans une zone libre, raccord de la fiche de parc, vis du nez du marchepied
D = "refonte/escalier_coffre/"
def change(f, L):
    s = open(D + f, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(D + f, "w", encoding="utf-8", newline="\n").write(s); print(f, len(L), "changements")
change("essai_coffre.py", [
    ('pose("coffre_eps", "SOUTE_ELEC", (12.70, 9.88, -82.2),', 'pose("coffre_eps", "SOUTE_ELEC", (12.70, 9.82, -85.58),'),
    ('S_(5.30, 1.72, 1.52, .78), S_(8.05, 1.62, 1.46, .80), S_(8.35, 1.50, 1.36, .85), S_(8.42, 1.36, 1.22, .9)]', 'S_(5.30, 1.72, 1.52, .78), S_(8.34, 1.60, 1.46, .86), S_(8.43, 1.48, 1.34, .90), S_(8.43, 1.22, 1.14, .95)]'),
    ('revolution([(8.36, 0), (8.36, .66), (8.50, .70), (8.62, .66), (8.70, .70), (8.82, .66), (8.90, .69), (9.02, .65), (9.10, .67), (9.45, .60), (9.50, .56), (9.50, 0)], 14, "rouge_peint", seuil=50)', 'revolution([(8.38, .50), (8.54, .50), (8.58, .66), (8.66, .69), (8.76, .64), (8.86, .68), (8.96, .63), (9.06, .67), (9.16, .62), (9.44, .59), (9.50, .54), (9.50, 0)], 14, "rouge_peint", seuil=50)'),
])
change("essai_dessins_coffre.py", [
    ('coffre_eps=(3.40, .80)', 'coffre_eps=(2.95, .80)'),
    ('t.cadre(-1.70, -.40, 1.70, .40, .06, fond=noir); t.cadre(-1.655, -.355, 1.655, .355, .04, coul=clair, ep=.014); t.texte(-1.52, .150, "ELECTRICAL POWER SYSTEM BOX", police(B, .122), blanc, "l", 3.04); t.barre(-1.52, 1.52, .015, .010, clair); f = police(A, .098); t.texte(-1.52, -.165, "EPS", police(B, .150), blanc, "l", .42)', 't.cadre(-1.475, -.40, 1.475, .40, .06, fond=noir); t.cadre(-1.43, -.355, 1.43, .355, .04, coul=clair, ep=.014); t.texte(-1.31, .150, "ELECTRICAL POWER SYSTEM BOX", police(B, .118), blanc, "l", 2.62); t.barre(-1.31, 1.31, .015, .010, clair); f = police(A, .094); t.texte(-1.31, -.165, "EPS", police(B, .150), blanc, "l", .42)'),
    ('t.texte(-.78, -.100, "28 V DC - MAIN BUS BAR", f, blanc, "l"); t.texte(-.78, -.250, "ISOLATE BATTERY BEFORE OPENING", police(A, .074), (226, 176, 40, 255), "l")', 't.texte(-.66, -.100, "28 V DC - MAIN BUS BAR", f, blanc, "l"); t.texte(-.66, -.250, "ISOLATE BATTERY BEFORE OPENING", police(A, .074), (226, 176, 40, 255), "l", 1.96)'),
])
change("essai_escalier.py", [
    ('''    R = []; d = np.array([-math.sin(K.MP_LD * math.pi / 180), -math.cos(K.MP_LD * math.pi / 180)]); n = np.array([-d[1], d[0]]); f = F.applique(K.MP_HD, (-.37, -10.3, 0))[:2]; q = f + d * (f[1] + 11.335) / -d[1] + n * .083
    for z in (1.45, -1.47, -2.06): R.append(((*(q + n * .012), z), (*n, 0), 25 + 40 * z))
    R.append(((*(q - n * .083), 2.055), (*n, 0), 10))
    for z in (1.42, -1.42): R.append(((NZ[0] - .42, NZ[1] + RN, z), (0, 1, 0), 50 * z))
    return tetes(R, .26)
''', '''    d = np.array([-math.sin(K.MP_LD * math.pi / 180), -math.cos(K.MP_LD * math.pi / 180)]); n = np.array([-d[1], d[0]]); f = F.applique(K.MP_HD, (-.37, -10.3, 0))[:2]; pied = lambda y, e: f + d * (f[1] - y) / -d[1] + n * e
    a, b = pied(-11.20, .10), pied(Y_LEV, .09); t = (b - a) / np.linalg.norm(b - a); m = np.array([-t[1], t[0]]); m = m if m @ n > 0 else -m; q = (a + b) / 2      # la levre s'amincit vers le bas : les tetes suivent sa vraie face, et tiennent dans sa hauteur
    return tetes([((*q, z), (*m, 0), 25 + 40 * z) for z in (1.45, -1.47, -2.06)], .215) + tetes([((*pied(-11.335, 0), 2.055), (*n, 0), 10)] + [((NZ[0] - .42, NZ[1] + RN, z), (0, 1, 0), 50 * z) for z in (1.42, -1.42)], .26)
'''),
])
