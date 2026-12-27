# -*- coding: utf-8 -*-
import os
S = "H:/TBM 980/TBM 960/TBM projet tempo/tablette/src/"
def r(f, L):
    s = open(S + f, encoding="utf-8", newline="").read()
    for a, b, n in L: assert s.count(a) == n, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(S + f + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(S + f + ".neuf", S + f); print("ok", f)
r("fabrique_tablette.py", [('"TAB_ZONE_TABLETTE": "TAB_CORPS", "TAB_ZONE_BOUTON": "TAB_CORPS"', '"TAB_ZONE_PINCE_H": "TAB_CORPS", "TAB_ZONE_PINCE_B": "TAB_CORPS", "TAB_ZONE_BOUTON": "TAB_CORPS"', 1)])
s = open(S + "comportement.py", encoding="utf-8", newline="").read(); a = s.index('\t\t<Component ID="TABLETTE_RANGER">'); b = s.index("</Component>", a) + len("</Component>"); c = s[a:b]; assert c.count("TAB_ZONE_TABLETTE") == 1 and c.count("TABLETTE_CADRE") == 1
fin = "\r\n" if "\r\n" in s else "\n"
s = s[:a] + fin.join(c.replace("TABLETTE_RANGER", "TABLETTE_RANGER_" + x).replace("TAB_ZONE_TABLETTE", "TAB_ZONE_PINCE_" + x).replace("TABLETTE_CADRE", "TABLETTE_PINCE_" + x) for x in "HB") + s[b:]
assert s.count('UITitle = "Tablette"') == 1; s = s.replace('UITitle = "Tablette"', 'UITitle = "Tablet"')
open(S + "comportement.py.neuf", "w", encoding="utf-8", newline="").write(s); os.replace(S + "comportement.py.neuf", S + "comportement.py"); print("ok comportement")
r("rend.py", [('"TAB_ZONE_TABLETTE", ', '"TAB_ZONE_PINCE_H", "TAB_ZONE_PINCE_B", ', 1)])
