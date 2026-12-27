# -*- coding: utf-8 -*-
"""scenarios.py : l'inversion se controle a 83,5 %, avec la reponse lente et peu amortie relevee dans le jeu a bas regime (1.38 rad/s, .34), et par temps chaud. Une seule fois."""
import os
p = "H:/TBM 980/TBM 960/TBM projet tempo/systemes/scenarios.py"; s = open(p, encoding="utf-8", newline="").read(); n = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n")
def r(a, b, c=1):
    global s
    assert s.count(a) == c, (s.count(a), a); s = s.replace(a, b)
r("w, z = 2.6, .62; a = w * w", "w, z = getattr(s, \"wz\", (2.6, .62)); a = w * w")
i = s.index("    a.manette = -25; a.va(8); verifie(\"inversion a fond\""); j = s.index("\n", i)
s = s[:i] + '''    a.manette = -25; a.wz = (1.38, .34); a.hist = []; a.va(12); mx = max(h[1] for h in a.hist); verifie("inversion a fond, sans depassement", abs(a.n1 - 83.5) < .4 and mx < 84.4, "Ng %.1f, maxi %.1f, couple %.1f %%" % (a.n1, mx, a.hist[-1][2])); a.manette = 0; a.va(10); a.wz = (2.6, .62)
    b = Avion(oat=45); b.feu = b.vanne = 1; b.n1 = 61.6; b.np = 1157; b.wz = (1.38, .34); b.va(5); b.manette = -25; b.hist = []; b.va(12); mx = max(h[1] for h in b.hist); verifie("inversion a fond par 45 C", mx / b.th() < 83.5, "Ng %.1f, corrige %.1f, maxi corrige %.1f" % (b.n1, b.n1 / b.th(), mx / b.th()))''' + s[j:]
open(p + ".neuf", "w", encoding="utf-8", newline="").write(s.replace("\n", n)); os.replace(p + ".neuf", p); print("scenarios.py a jour")
