s=open("maille_v6.py",encoding="utf-8").read()
i=s.index("# ------------------------------------------------------------------ la grande nappe"); j=s.index("def dos_de_bosse(r, B):")
s=s[:i]+open("reprise/nappe_corps.py",encoding="utf-8").read()+s[j:]
a=s.index("def mur(c):"); b=s.index("TOL = sys.argv"); s=s[:a]+s[b:]
a=s.index("_MONO = {}"); b=s.index("def fond(d):"); s=s[:a]+s[b:]
s=s.replace("np.arange(0, 52, 4)]; o = []","np.arange(0, 38, 3)]; o = []")
a="(L == l_).sum() > 200]"; assert s.count(a)==1; s=s.replace(a,"(L == l_).sum() > 200 or (L == l_).sum() < 2]")      # triangle orphelin de 1 mm2, cache
open("maille.py","w",encoding="utf-8").write(s)
