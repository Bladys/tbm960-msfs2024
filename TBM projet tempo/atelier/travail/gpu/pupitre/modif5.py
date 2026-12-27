import sys
f = sys.argv[1]; t = open(f, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
rem('''H_HAUT = 1566.0                                                                   # la façade monte derrière le pli blanc du toit [E]''', '''Y_HAUT = R(G.H_TOIT) - PLI_BLANC + 6.0                                             # la façade monte de 6 mm derrière le pli blanc du toit [E]''')
rem('''AV.v(R(H_HAUT))''', '''AV.v(Y_HAUT)''')
rem('''cadre(-l / 2 - 13, l / 2 + 13, -h / 2 - 12, h / 2 + 8, 19, k=3)''', '''cadre(-l / 2 - 13, l / 2 + 13, -h / 2 - 12, h / 2 + 7, 18, k=3)''')
open(f, "w", encoding="utf-8").write(t); print("ok", t.count("H_HAUT"))
