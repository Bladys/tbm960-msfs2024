import sys
f = sys.argv[1]; t = open(f, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
rem('''bl(cadre(-l / 2 - 13, l / 2 + 13, -h / 2 - 12, h / 2 + 7, 18, k=3), -5.4, -1.4, .8, SOMBRE)''', '''bl(cadre(-l / 2 - 13, l / 2 + 13, -h / 2 - 12, h / 2 + 7, 18, k=3), -5.4, -1.4, .8, SOMBRE, trous=[cadre(-l / 2 + 9, l / 2 - 9, -h / 2 + 9, h / 2 - 9, 6, k=2)])''')
open(f, "w", encoding="utf-8").write(t); print("ok")
