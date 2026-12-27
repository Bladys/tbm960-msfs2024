import sys
f = sys.argv[1]; t = open(f, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
rem('''C = [(x - 8, -s - 24), (x - 38, -s - 24), (lat(18), -18), (D - .7, -cs), (D - .7, -55), (x - 24, -55), (x - 17, -47)]; p, v = Piece(), []''',
    '''C = [(x - 3, -s - 24), (x - 38, -s - 24), (lat(18), -18), (D - .7, -cs), (D - .7, -63), (x - 15, -63), (x - 7, -54)]; p, v = Piece(), []      # elle dépasse du montant d'une demi-largeur de tube vue sous l'angle de la planche A''')
rem('''a, b = np.array([x - 17, -47.0]), np.array([x - 8, -s - 24]); m = a + (b - a) * .18''', '''a, b = np.array([x - 7, -54.0]), np.array([x - 3, -s - 24]); m = a + (b - a) * .12''')
rem('''for z in (-23, 23)]''', '''for z in (-20, 20)]''')
open(f, "w", encoding="utf-8").write(t); print("ok")
