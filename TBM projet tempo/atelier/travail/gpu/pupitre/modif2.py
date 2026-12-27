import sys
f = sys.argv[1]; t = open(f, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
# --- pied de l'arceau : hors de la bande noire de la caisse
rem('''A_ = G.ARCEAU; LAT_PIED = A_["lat"] - 5.0; Y_PIED = float(A_["pied"][1])          # pied rentré de 5 mm seulement : à 392 (G) le tube couperait le flanc blanc [E]''',
'''A_ = G.ARCEAU; S_PIED, Y_PIED = float(A_["pied"][0]), float(A_["pied"][1]); BANDE = 3.1      # épaisseur de la bande noire de la caisse, devant le flanc
LAT_PIED = max(A_["pied"][2], G.DEMI + BANDE + A_["section"][0] / 2 + 1.0)        # 408 : à 392 (G) le tube entrerait de 15 mm dans la caisse ; montants droits vus de face, comme sur la planche B [E]
H_BRIDE = (A_["pied"][1] + A_["h_haut"]) / 2                                      # « à mi-hauteur » (fiche) : 1174, juste sous le pli blanc sur les planches A, B et C ; bride_h (1085) les contredit, voir le rapport''')
rem('''(sp, _, _), x, s = A_["pied"], A_["lat"], A_["s"]''', '''sp, x, s = S_PIED, A_["lat"], A_["s"]''')
rem('''    for C, p in ((L[0], P[0]), (L[-1], P[-1])):                                     # cordon de soudure au pied
        o = C.mean(0); w = (C - o) * (1, 0, 1); w /= np.linalg.norm(w, axis=1)[:, None]; b = lambda e, y: C + w * e + (0, y, 0); q = q + loft([b(-.7, 4.6), b(2.6, 3.2), b(4.8, -.4), b(-.7, -.4)], "gpu_arceau", boucle=True)''',
'''    for C, u in ((L[0], T_[0]), (L[-1], T_[-1])):                                   # cordon de soudure au pied, couché le long du tube incliné
        o = C.mean(0); w = (C - o) * (1, 0, 1); w /= np.linalg.norm(w, axis=1)[:, None]; b = lambda e, y: C + w * e + u * (y / u[1]); q = q + loft([b(-.8, 4.4), b(1.6, 3.4), b(3.6, .4), b(-.8, .4)], "gpu_arceau", boucle=True)''')
rem('''à hauteur G.ARCEAU["bride_h"], serré par deux vis"""
    y = R(A_["bride_h"])''', '''à mi-hauteur de l'arceau, serré par deux vis"""
    y = R(H_BRIDE)''')
# --- poignées : embouts saillants, montants du cadre en retrait
a = t.index("def poignees():"); b = t.index("# ================================================================== sortie du câble"); t = t[:a] + '''def poignees():
    """deux poignées dans des fentes profondes : embouts saillants haut et bas, montants plus bas, barre en retrait"""
    p, b, Q = Piece(), Piece(), []; l, h = POIGNEE["l"] - 15, POIGNEE["h"] - 13; eh, eb = .20 * h, .18 * h; y0, y1 = -h / 2 + eb, h / 2 - eh
    for s in (-1, 1):
        M = av(s * POIGNEE["lat"], POIGNEE["y"]); p = p + bac(M, POIGNEE["l"], POIGNEE["h"], 9, 52)
        p = p + bl(cadre(-l / 2 + 1, l / 2 - 1, -h / 2 + 3, h / 2 - 3, 3, k=2), -11, .4, 1.0, NOIR, trous=[cadre(-l / 2 + 7, l / 2 - 7, y0 - 2, y1 + 2, 1.6, k=2)]).T(M)
        for u, v, r in ((y1, h / 2, (2, 2, 6, 6)), (-h / 2, y0, (6, 6, 2, 2))): p = p + bl(cadre(-l / 2, l / 2, u, v, r, k=3), -12, 4.4, 2.2, NOIR).T(M) + bo((-l / 2 + 3, l / 2 - 3), (u + 1.2, v - 3), (-52.6, -11), NOIR).T(M)
        b = b + rv([(y0 - 6, 0), (y0 - 6, 12), (y1 + 6, 12), (y1 + 6, 0)], 16, PLAST).T(M @ dep(0, 0, -21) @ repere((0, 0, 0), (0, 1, 0), (1, 0, 0))); Q += [M @ dep(0, (y1 + h / 2) / 2 + 4, 4.4), M @ dep(0, (y0 - h / 2) / 2 - 4, 4.4)]
    return p, b, Q


''' + t[b:]
# --- capot : lèvre plus haute, grands arrondis, relief en coin
rem('''r = lambda e, n: coupe(W - 9 - e, tD + 10 + e, tC - 5 - e, 22, n, tC - 40, 12)''', '''r = lambda e, n: coupe(W - 8 - e, tD + 10 + e, tC - 8 - e, 27, n, tC - 44, 12)''')
rem('''    p = p + (bl([(-58, 7), (58, 7), (61, .67 * H), (-61, .67 * H)], -.6, 1.4, 1.1, NOIR) + bl(cadre(-W + 4, W - 4, .71 * H, H - 3, (2, 2, 8, 8), k=3), -.6, 1.4, 1.0, NOIR)).T(F_SORTIE @ M)''',
'''    k = np.array([(-46, 6), (46, 6), (57, .66 * H), (-57, .66 * H)]); d = np.array([(1.4, 1.6), (-1.4, 1.6), (-1.0, -1.0), (1.0, -1.0)]); q = F_SORTIE @ M      # relief en coin, plus haut vers l'arête avant : ses deux angles bas font les ombres de la planche A
    p = p + loft([dans(q, k, -.6), dans(q, k, (3.0, 3.0, .3, .3)), dans(q, k + d, (4.2, 4.2, .9, .9))], NOIR) + bl(cadre(-W + 4, W - 4, .71 * H, H - 3, (2, 2, 8, 8), k=3), -.6, 1.4, 1.0, NOIR).T(q)''')
# --- renfoncement des prises : remonté d'un bloc au-dessus du bord du panneau
rem('''_a = G.ARRIVEE; _y0 = max(R(_a["h"][0]), G.FACE_AV["bas"] + 6.0); NICHE = dict(l=2 * _a["lat"], y=(_y0 + R(_a["h"][1])) / 2, h=R(_a["h"][1]) - _y0, prof=34.0); Y_PRISES = max(R(_a["prises"][0][1]), _y0 + _a["d"] / 2 + 16)      # bas remonté au-dessus du bord du panneau (598) [E]''',
'''_a = G.ARRIVEE; _y0 = max(R(_a["h"][0]), G.FACE_AV["bas"] + 7.0); _y1 = min(R(_a["h"][1]) + _y0 - R(_a["h"][0]), R(G.TRIANGLE["h"][0]) - 28.0)      # remonté d'un bloc au-dessus du bord bas du panneau (598), sans toucher au triangle [E]
NICHE = dict(l=2 * _a["lat"], y=(_y0 + _y1) / 2, h=_y1 - _y0, prof=34.0); Y_PRISES = (_y0 + _y1) / 2 - 1.0''')
rem('''min(R(_G["h"][1]), Y_CASSE - 20.0)''', '''min(R(_G["h"][1]), Y_CASSE - 27.0)''')
open(f, "w", encoding="utf-8").write(t); print("ok")
