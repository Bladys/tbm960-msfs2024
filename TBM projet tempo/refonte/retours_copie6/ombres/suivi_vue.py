import json,glob
for f in sorted(glob.glob("refonte/retours_copie6/ombres/c6_*_suivi.json")):
    d=json.load(open(f,encoding="utf8")); print(f[-16:], len(d), list(d)[:8] if isinstance(d,dict) else type(d))
