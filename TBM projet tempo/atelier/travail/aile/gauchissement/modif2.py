import sys
def modif(f, L):
    s = open(f, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
    open(f, "w", encoding="utf-8").write(s)
modif(sys.argv[2], [("X_TIGES = (203.50, 202.70) ", "DX_TAB = .40      # commande du compensateur decalee de 10 mm vers le bout : table des points (700A, 850, 900) a +-10 mm, N2PD donne +25 mm\nX_TIGES = (203.50 + DX_TAB, 202.70 + DX_TAB) ")])
modif(sys.argv[1], [("GOUTTE = dict(x=203.10,", "GOUTTE = dict(x=203.10 + K.DX_TAB,"),
    ("A3 = [(203.12, -174.36), (204.72, -176.66), (201.93, -176.52)]; q = enveloppe([(-x, a, r) for (x, a), r in zip(A3, (.30, .30, .22))] + [(-202.02, -177.20, .18), (-204.18, -177.16, .18)], 12)", "dx = K.DX_TAB; A3 = [(203.12 + dx, -174.36), (204.86 + dx, -176.66), (201.80 + dx, -176.52)]; q = enveloppe([(-x, a, r) for (x, a), r in zip(A3, (.30, .30, .22))] + [(-202.02 - dx, -177.20, .18), (-204.18 - dx, -177.16, .18)], 12)"),
    ("t = uvb([(203.72, -175.65), (203.90, -177.20), (203.0, -177.21), (202.30, -176.90), (202.62, -175.85)])", "t = uvb([(x + dx, a) for x, a in ((203.72, -175.65), (203.90, -177.20), (203.0, -177.21), (202.30, -176.90), (202.62, -175.85))])"),
    ("x0, l, e = 203.035, .43, .07; a1 = float(G.a_bf(203.1)) + .54", "x0, l, e = 203.035 + dx, .43, .07; a1 = float(G.a_bf(x0)) + .54"),
    ("o, n = sur(203.1, -169.35); z = -n", "o, n = sur(203.1 + dx, -169.35); z = -n")])
