# -*- coding: utf-8 -*-
"""sixieme passe sur l'issue : structure noire allegee, aretes soudees."""
import sys
F = sys.argv[1]; t = open(F, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:160]); t = t.replace(a, b)


rem('c = _ci(.014, 5.0); p = issue_ouvre(anneau(KI, c, [(-.14, -.07)', 'c = _ci(.022, 4.6); p = issue_ouvre(anneau(KI, c, [(-.14, -.07)')
rem('r = p + issue_ouvre(bac); r.sens = True; return r ', 'r = p + issue_ouvre(bac); r.sens = True; r.angle = 100.0; return r ')
open(F, "w", encoding="utf-8", newline="\n").write(t); print("ok")
