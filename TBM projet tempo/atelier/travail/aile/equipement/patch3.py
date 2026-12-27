import os
f = os.environ["FDW"] + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
rempl("pli = lambda t: _sur_cyl(*_fin(_PLI, t).T);", "pli = lambda t: _sur_cyl(*np.moveaxis(_fin(_PLI, t), -1, 0));")
open(f, "w", encoding="utf8").write(s)
