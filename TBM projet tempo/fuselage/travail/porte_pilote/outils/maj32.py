def ouvre(n): return open("blocs/" + n, encoding="utf-8").read()
def ferme(n, t): open("blocs/" + n, "w", encoding="utf-8", newline="\n").write(t)
def rem(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:100]); return t.replace(a, b)
t = ouvre("35_charnieres.py"); t = rem(t, "(-1.0, -1.22), (-.10, -1.22), (.45, -.62)", "(-1.0, -1.22), (.17, -1.22), (.47, -.62)"); ferme("35_charnieres.py", t)
t = ouvre("60_champs.py"); t = rem(t, "tri=(4510, 4600, 1600)", "tri=(4470, 4560, 1580)"); ferme("60_champs.py", t); print("ok")
