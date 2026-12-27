import os
p = "H:/TBM 980/TBM 960/TBM projet tempo/systemes/source.py"; s = open(p, encoding="utf-8", newline="").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
r("1.6 * L_U_BATT * (1 - A_PARC)", "0.028 * L_U_BATT * L_U_BATT * (1 - A_PARC)")
r("if t > 0.1 and A_NP > 1850 and abs(ec) < 12 and abs(L_SYS_ORDRE - A_N1) < 1.2:", "if t > 0.1 and A_NP > 1850 and abs(ec) < 8 and abs(L_SYS_ORDRE - A_N1) < 0.6 and abs(but - L_SYS_ORDRE) < 0.6 and L_SYS_PROT <= 0:")
r("but - L_SYS_ORDRE))\n    A_NG_ORDRE", "(but - L_SYS_ORDRE) * min(1, 3 * dt)))\n    A_NG_ORDRE")
open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p); print("ok")
