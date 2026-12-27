import sys
f = sys.argv[1]; t = open(f, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
# touches : capuchon epais a grands coins, cadre plus fin
a = t.index("def touches():"); b = t.index("M_ARRET, M_MARCHE"); t = t[:a] + '''def touches():
    """quatre touches carrées : cadre mince d'aluminium, capuchon noir épais à coins ronds ; celle du bas à gauche porte une pastille rouge (planches A et B)"""
    c = bl(rc(30, 30, 5, pas=30), -.6, 3.2, .9, "alu_brut", trous=[rc(25.8, 25.8, 4.0, pas=45)]); C = cadre(-12.4, 12.4, -12.4, 12.4, 4.2, k=3); q = lisse(loft([dans(np.eye(4), C * k_, z) for k_, z in ((1, -.5), (1, 7.8), (.93, 9.8), (.80, 10.6))], PLAST), 40); p = Piece()
    r = rv([(10.0, 0), (10.0, 8.8), (11.6, 8.8), (12.6, 7.6), (13.1, 0)], 16, "gpu_rouge", seuil=60)
    for i, (lat, h) in enumerate(G.TOUCHES): p = p + (c + q + (r if i == 1 else Piece())).T(pu(lat, MV.montee(h)))
    return p


''' + t[b:]
# capot : un peu plus etroit vers l'avant
rem('''f = lambda d: 1 - .055 * (d - 1.6) / 88      # largeur : un peu moins à l'avant''', '''f = lambda d: 1 - .10 * (d - 1.6) / 88      # largeur : 10 % de moins à l'avant (planches A, B et C)''')
rem('''k = np.array([(-46, 6), (46, 6), (57, .66 * H), (-57, .66 * H)])''', '''k = np.array([(-45, 6), (45, 6), (57, .66 * H), (-57, .66 * H)])''')
rem('''bl(cadre(-W + 4, W - 4, .71 * H, H - 3, (2, 2, 8, 8), k=3)''', '''bl(cadre(-W + 5, W - 5, .71 * H, H - 3, (2, 2, 8, 8), k=3)''')
open(f, "w", encoding="utf-8").write(t); print("ok")
