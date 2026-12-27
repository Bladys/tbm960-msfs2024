f="src/pieces6_prise.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("CHARGE = (","PIED = (1.8, 1.0)                                                                     # > 1 : le bout descend tot, puis son pied s'etire\nCHARGE = (")
r("""D[h] = _lit_plaque(_M["pl", k], x[h], s[h]) if h.any() else 0;""","""L = abs(n[0] - n[1]); D[h] = _lit_plaque(_M["pl", k], XC + n[1] + (n[0] - n[1]) * (1 - np.clip(1 - t[h] / L, 0, 1) ** PIED[k]), s[h]) if h.any() else 0;""")
open(f,"w",encoding="utf-8",newline="\n").write(s)
