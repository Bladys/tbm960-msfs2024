# -*- coding: utf-8 -*-
"""Inversion : le jeu coupe le carburant quand l'helice passe 1925 tr/min en inversion (Ng 86 -> 73, toutes les 5,6 s). On reste dessous : 83,5 % au lieu de 84, moins par temps chaud, et un amortissement sur la vitesse de Ng. Une seule fois."""
import os
p = "H:/TBM 980/TBM 960/TBM projet tempo/systemes/source.py"; s = open(p, encoding="utf-8", newline="").read(); n = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n")
def r(a, b, c=1):
    global s
    assert s.count(a) == c, (s.count(a), a); s = s.replace(a, b)
r("        but = rs + (84 * rt - rs) * min(1, -t / 0.25)      # a fond : 16 % de couple a 1 900 tr/min, la limite d'inversion du manuel\n        L_SYS_TRIM = 0\n",
  "        but = rs + ((83.5 - 9 * (th - 1)) * rt - rs) * min(1, -t / 0.25)      # a fond : helice vers 1 810 tr/min. Au-dela de 1 925 en inversion, le jeu coupe le carburant et le regime pompe\n        L_SYS_TRIM = 0\n")
r("    L_SYS_ORDRE += min(monte, max(-(7 if L_SYS_ORDRE < 72 else 13) * dt, (but - L_SYS_ORDRE) * min(1, 3 * dt)))\n    A_NG_ORDRE = L_SYS_ORDRE\n",
  "    L_SYS_ORDRE += min(monte, max(-(7 if L_SYS_ORDRE < 72 else 13) * dt, (but - L_SYS_ORDRE) * min(1, 3 * dt)))\n    L_SYS_DNG += ((A_N1 - L_SYS_N1P) / max(dt, 0.01) - L_SYS_DNG) * min(1, 8 * dt)\n    L_SYS_N1P = A_N1\n    A_NG_ORDRE = L_SYS_ORDRE - (0.66 * min(12, max(-12, L_SYS_DNG)) if t < -0.002 else 0)\n")
open(p + ".neuf", "w", encoding="utf-8", newline="").write(s.replace("\n", n)); os.replace(p + ".neuf", p); print("source.py : loi d'inversion corrigee")
