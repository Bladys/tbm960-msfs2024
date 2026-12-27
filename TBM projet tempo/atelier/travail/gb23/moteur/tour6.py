import sys
D = sys.argv[1]; nom = D + "/part2.py"; s = open(nom, encoding="utf8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (nom, s.count(a), a[:100]); s = s.replace(a, b)
r('''    p = p + an(c(251, 311, 9, 1), [(0, 106.6), (0, 177), (3, 181.4)], PLAST, FD, bouts=(False, True))''',
'''    q = [v for v in c(251, 311, 9, 1) if not (v[0] > 50 and v[1] < 270)]; i = max(range(len(q)), key=lambda k: q[k][0] - 9 * (q[k][1] > 290)) if False else next(k for k in range(len(q)) if q[k][0] > 50); q[i:i] = [(43, 251), (43, 270.4), (74, 270.4)]      # coin bas avant échancré : le filtre à gazole s'y loge (le plan le montre devant le boîtier)
    p = p + an(q, [(0, 106.6), (0, 177), (3, 181.4)], PLAST, FD, bouts=(False, True))''')
s = s.replace('''i = max(range(len(q)), key=lambda k: q[k][0] - 9 * (q[k][1] > 290)) if False else next(k''', '''i = next(k''')
open(nom, "w", encoding="utf8").write(s)
