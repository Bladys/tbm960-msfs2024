"""Pieces mobiles deux a deux, dans toutes leurs positions."""
import runpy, io, contextlib
b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("verif.py", run_name="__main__")
S, M, bouge, croise = Q["S"], Q["M"], Q["bouge"], Q["croise"]
def pos(n): return M[n]["positions"].items()
for a, c in (("SUP_014", "SUP_015"), ("DIS_001", "DIS_002"), ("SUP_033", "SUP_034"), ("SUP_012", "SUP_011"), ("SUP_013", "SUP_011"), ("SUP_017", "SUP_015"), ("SUP_016", "SUP_015"), ("SUP_035", "SUP_034")):
    R = []
    for ka, xa in pos(a):
        for kc, xc in pos(c):
            n = len(croise(bouge(S[a][0], M[a], xa), S[a][1], bouge(S[c][0], M[c], xc), S[c][1])); R.append("%s/%s %s" % (ka, kc, "ok" if not n else "TRAVERSE %d" % n))
    print(a, c, ":", " ; ".join(R))
