import os
p = "H:/TBM 980/TBM 960/TBM projet tempo/systemes/source.py"; s = open(p, encoding="utf-8", newline="").read(); a = '("TAB_UNITES", 0)'; assert s.count(a) == 1 and "SIMBRIEF_ID" not in s
s = s.replace(a, a + ', ("SIMBRIEF_ID", 0)'); open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p)
q = "H:/TBM 980/TBM 960/TBM projet tempo/systemes/CONTRAT.md"; t = open(q, encoding="utf-8").read(); b = "| `SYS_*` | SYS |"; assert t.count(b) == 1
t = t.replace(b, "| `SIMBRIEF_ID` P | TAB | identifiant SimBrief de l'utilisateur, 0 = aucun |\n" + b); open(q + ".neuf", "w", encoding="utf-8").write(t); os.replace(q + ".neuf", q); print("ok")
