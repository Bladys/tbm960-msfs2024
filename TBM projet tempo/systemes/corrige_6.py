import os
def r(p, L):
    s = open(p, encoding="utf-8", newline="").read()
    for a, b in L: assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
    open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p)
T = "H:/TBM 980/TBM 960/TBM projet tempo/"
r(T + "systemes/source.py", [('    "DENS": [(0.000587, 0.6),', '    "SEP": [(0, 1), (10, 0.965), (20, 0.96), (30, 0.915), (37, 0.82), (45, 0.71)],\n    "DENS": [(0.000587, 0.6),'),
  ("    ecart = A_OAT + 273.15 - 288.15 * pow(A_PAMB / 1013.25, 0.190263)\n", "    pi = pow(A_PAMB / 1013.25, 0.190263)\n    ecart = A_OAT + 273.15 - 288.15 * pi\n    coin = max(0, 1 - abs(ecart - 30) / 7) * (0.035 - 1.27 * (1 - pi))\n"),
  ("* (1 - 0.0015 * pow(max(0.001, ecart - 8), 1.45) * A_SOL)", "* (1 + (T(ecart, \"SEP\") + coin - 1) * A_SOL)")])
print("ok")
