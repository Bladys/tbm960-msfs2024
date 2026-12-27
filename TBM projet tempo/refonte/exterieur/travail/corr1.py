import re
f = "rendu.py"; t = open(f, encoding="utf-8").read()
a = "ok, C, al, I, Z\n    ok, C, al, I, Z = couche"; assert t.count(a) == 1
b = 'C[der & (cat == 0)] = (.9, 0, .55); return ok, C, al, I, Z'; assert t.count(b) == 1
t = t.replace(b, 'C[der & (cat == 0)] = (.9, 0, .55)\n        if cat == 2: C = F * ciel(R, ru) + F * np.minimum(2.6 * nl * sh * sp, 8)[:, None] + alb * am * al[:, None] * .5; al = np.clip(F[:, 0] + al, 0, 1)\n        return ok, C, al, I, Z')
c = 'vu[ok2] = np.clip(a2_, .06, 1)'; assert t.count(c) == 1; t = t.replace(c, 'vu[ok2] = a2_')
c = 'im * (1 - vu) + c2 * .8'; assert t.count(c) == 1; t = t.replace(c, 'im * (1 - vu) + c2')
open(f, "w", encoding="utf-8", newline="\n").write(t)
