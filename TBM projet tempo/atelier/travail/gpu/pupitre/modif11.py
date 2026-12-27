import sys
f = sys.argv[1]; t = open(f, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
rem('''r = R_CABLE + 2.0; p = rv([(-17, r), (-17, r + 8.4), (.8, r + 8.4), (3.8, r + 4.6), (2.0, r)]''', '''r = R_CABLE + 2.6; p = rv([(-17, r), (-17, r + 7.8), (.8, r + 7.8), (3.8, r + 4.2), (2.0, r)]''')
open(f, "w", encoding="utf-8").write(t); print("ok")
