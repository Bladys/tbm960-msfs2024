from calage import *
P = []; nom = []; w = []
def p(X, u, n, k=1.0): P.append((np.asarray(X, float).reshape(3), u)); nom.append(n); w.append(k)
ar = lambda x, y: (450 + x / 1.4, 2200 + y / 1.4); av = lambda x, y: (2600 + x / 1.3, 1200 + y / 1.3)
p((-14.81, 7.32, -312.20), ar(115, 713), "statique")
p(flanc(-305.70, 18.78), ar(335, 143), "tri ar"); p(flanc(-303.12, 18.52), ar(431, 148), "tri av"); p(flanc(-304.55, 16.95), ar(372, 237), "tri bas")
p(flanc(-289.35, -1.4), ar(947, 1125), "fente 1"); p(flanc(-285.5, -2.2), ar(1096, 1157), "fente 5"); p(flanc(-283.95, -2.5), ar(1155, 1177), "fente 6"); p(flanc(-280.1, -3.3), ar(1303, 1212), "fente 10")
a, y = F._HD["R4"]; p(flanc(a - 5.35, y), av(154, 1270), "R4 ar"); p(flanc(a + 5.35, y), av(633, 1262), "R4 av"); p(flanc(a, y + 6.25), av(400, 950), "R4 haut"); p(flanc(a - .8, y - 6.35), av(330, 1588), "R4 bas")
a, y = -207.3, F._HD["R3"][1]; p(flanc(a - 5.35, y - .5), av(1291, 1200), "R3 ar"); p(flanc(a - 1.8, y + 6.2), av(1480, 865), "R3 haut"); p(flanc(a - 2.6, y - 6.3), av(1440, 1526), "R3 bas")
best = None
for d in ((-300, 5, -150), (-400, 0, -200), (-250, -5, -120), (-500, 0, -260), (-200, 0, -200)):
    for f0 in (3500, 6000, 9000):
        try: c, e = cale(P, 3840, 5120, f0, d, (-20, 10, -262), poids=w)
        except Exception as ex: continue
        q = np.sqrt((e ** 2).sum(1).mean()); best = (q, c, e) if best is None or q < best[0] else best
q, c, e = best; print("f %.0f pos %s k1 %.4f eqm %.2f px" % (c["f"], np.round(c["pos"], 1), c["k1"], q))
for n, d in zip(nom, e): print("%-14s %6.1f %6.1f" % (n, *d))
json.dump(c, open("cam_nx.json", "w"))
