"""Demandes croisees des huit lots, appliquees une fois sur les sources reunies (avion/src/fuselage).   python voisins.py"""
import ast, json, os
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/fuselage/"


class F:
    def __init__(s, n): s.n = n; s.p = D + n; b = open(s.p, "rb").read(); s.crlf = b"\r\n" in b; s.t = b.decode("utf-8").replace("\r\n", "\n"); s.k = 0
    def r(s, a, b, k=1):
        c = s.t.count(a); assert c == k, (s.n, "attendu %d, trouve %d" % (k, c), a[:140]); s.t = s.t.replace(a, b); s.k += k; return s
    def ecrit(s): ast.parse(s.t); open(s.p, "wb").write((s.t.replace("\n", "\r\n") if s.crlf else s.t).encode("utf-8")); print("%-30s %d corrections" % (s.n, s.k))


# peau : entailles des charnieres de la porte pilote reunies au trou de la porte ; petite trappe a six cotes dessinee en double de la porte de purge du coffre
F("pieces_fus_peau.py").r('''H.append(c); print("  trou", n, "dans", nom)
''', '''H.append(c); print("  trou", n, "dans", nom)
    H = importlib.import_module("trous_fus_porte_pilote").fusionne(H)                # les entailles des charnieres s'ouvrent dans la baie
''').r('''    V = np.array([(12.63, -88.54), (15.02, -88.54), (16.21, -89.40), (15.15, -91.00), (12.94, -90.84), (12.63, -88.54)])      # petite trappe a six cotes sous le ventre, a gauche de la purge, et son loquet (photo AOPA 2024) [M]
    for Q in (V, np.array([(16.10, -89.60), (15.25, -90.10)])):
        q = np.concatenate([np.linspace(u, w, 9)[:-1] for u, w in zip(Q, Q[1:])] + [Q[-1:]]); J(np.abs(S.theta_x(q[:, 0], q[:, 1], True)), q[:, 1])
''', "").ecrit()
# images : retour a l'image 0 avant une vue porte fermee
F("rendre_fus.py").r("    for c in e:\n        if c in CLE_IMAGE", "    SC.frame_set(0)\n    for c in e:\n        if c in CLE_IMAGE").ecrit()
# porte de cabine : trou de garniture du hublot recalcule par le vitrage ; tablette au plus haut de sa mesure, pour prolonger celles de la cabine
F("pieces_fus_porte_cabine.py").r("[F.dans(K, \"F3\", F.BORD_GARNI)], -F.GARNI, .30, maille=(2.9, 5.0), petits=[rond2(", "[], -F.GARNI, .30, maille=(2.9, 5.0), petits=[__import__(\"pieces_fus_vitrage\").trou_garniture(K, \"F3\", .045)] + [rond2(") \
    .r("Y_TAB = 8.80 ", "Y_TAB = 9.20 ").r("dessus de la tablette de la porte [M] : 8,3 a 9,1 selon le calage (figure 7.2.4, photo de la cabine)", "dessus de la tablette de la porte [M] : 8,3 a 9,1 selon le calage (figure 7.2.4, photo de la cabine) ; mise au plus haut, celles de la cabine vont de 10,1 (avant) a 9,2 (arriere)") \
    .r('lieu(7.7, "ar")', 'lieu(8.1, "ar")').r("-197.80, -220.05, 8.2, float(", "-197.80, -220.05, 8.6, float(").ecrit()
# vitrage : haut de l'encadrement de la glace droite releve de ,9 [M] F-HAHF, N330KT, N961PG ; garniture fixe de l'issue ecartee de ,05 (le joint la frolait)
V = F("pieces_fus_vitrage.py"); a = V.t.index("FOND_DROITE, FOND_DROITE_BAS = "); b = V.t.index("\n", a) + 1; V.t = V.t[:b] + "HAUT_DROITE = .9                                    # le haut de l'encadrement de la glace droite monte de ,9 le long de la paroi [M] F-HAHF, N330KT, N961PG ; la garniture de la cabine le suit\n" + V.t[b:]
V.r("    return anneau(k, b, np.concatenate([tete, (1 - w) * np.array(FOND_DROITE) + w * np.array(FOND_DROITE_BAS), suite], 1), [GRIS] + [CREME] * (4 + len(FOND)))", "    r = np.concatenate([tete, (1 - w) * np.array(FOND_DROITE) + w * np.array(FOND_DROITE_BAS), suite], 1); r[:, 3:, 0] += HAUT_DROITE * np.clip((N[:, 1:2] - .25) / .4, 0, 1); return anneau(k, b, r, [GRIS] + [CREME] * (4 + len(FOND)))") \
    .r("(F.BORD_GARNI + 1.55 * h)", "(F.BORD_GARNI + 1.60 * h)").ecrit()
# budgets de triangles, sur la construction de cette nuit
F("controle_fus.py").r("vitrage=30000, porte_cabine=60000, escalier=45000, porte_pilote=45000, coffre=50000, cabine=92000, equipements=60000, empennage=70000, karman=45000", "vitrage=31000, porte_cabine=64000, escalier=45500, porte_pilote=45500, coffre=52500, cabine=95000, equipements=60000, empennage=72000, karman=45500").ecrit()
# photo du coffre : la trappe de parc y est ouverte
p = D + "photos_fus.json"; j = json.load(open(p, encoding="utf-8")); v = j["vues"]["ho_soute"]; print("ho_soute avant :", {k: v[k] for k in v if k != "camera"})
