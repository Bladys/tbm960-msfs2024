# Pour une page de SimVars : lit la colonne "Settable" (icone) et l'ecrit en clair.
# usage : doc_reglable.py <page> <sortie.tsv>
import sys, re, html, urllib.request
B = "https://docs.flightsimulator.com/msfs2024/retail/"
r = urllib.request.Request(B + sys.argv[1] + "/", headers={"User-Agent": "Mozilla/5.0"})
h = urllib.request.urlopen(r, timeout=90).read().decode("utf-8", "replace")
net = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
n = 0; vus = {}
with open(sys.argv[2], "w", encoding="utf-8") as f:
    f.write("SOURCE\t" + B + sys.argv[1] + "/\n")
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", h, re.S):
        c = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(c) >= 5:
            brut = re.sub(r"\s+", " ", c[-1]).strip()
            cle = re.sub(r'(d|points)="[^"]*"', "", brut)[:160]
            vus[cle] = vus.get(cle, 0) + 1
            f.write("\t".join([net(c[0]), net(c[1])[:80], net(c[2])[:600], net(c[3])[:120], cle]) + "\n"); n += 1
print(n, "lignes")
for k, v in sorted(vus.items(), key=lambda z: -z[1])[:12]: print(v, repr(k))
