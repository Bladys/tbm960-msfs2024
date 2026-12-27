W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
import re
f = W + "src/visionneur_donnees.py"; t = open(f, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in t else "\n"; t = t.replace("\r\n", "\n")
i = t.index("def numerote(L):"); j = t.index("numerote(pieces[n_h:])\n")
t = t[:i] + '''def numerote(L):
    """pieces de meme nom dans la liste : cote, puis rang de l'avant vers l'arriere, pour les distinguer."""
    import re
    par = {}
    for p in L:
        if p.get("m") is None: par.setdefault((p["g"], re.split(r" : (?![^(]*\\))", p["l"])[0]), []).append(p)
    for (_, nom), Q in par.items():
        if len(Q) < 2: continue
        c = [np.array(p["lo"]) + np.array(p["t"]) / 2 for p in Q]; cote = ["" if abs(x[0]) < 1.5 else "gauche" if x[0] > 0 else "droite" for x in c]; bas = nom.lower()
        for k in sorted(set(cote)):
            M = sorted((i for i, s in enumerate(cote) if s == k), key=lambda i: (-c[i][2], -c[i][1]))
            for n, i in enumerate(M, 1):
                s = ", ".join(x for x in (k if k and len(set(cote)) > 1 and "gauche" not in bas and "droit" not in bas else "", "n° %d" % n if len(M) > 1 else "") if x)
                if s: Q[i]["l"] = nom + " (" + s + ")" + Q[i]["l"][len(nom):]


''' + t[j:]
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", nl))
print("ok")
