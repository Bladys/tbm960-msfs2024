import os
ICI = os.path.dirname(os.path.abspath(__file__))
def corrige(nom, R):
    p = os.path.join(ICI, nom); s = open(p, encoding="utf-8", newline="").read()
    for a, b in R:
        assert s.count(a) == 1, (nom, s.count(a), a[:90]); s = s.replace(a, b)
    open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p); print(nom, len(R), "remplacements")
corrige("page_plan.py", [
    ("table.pile td+td{margin-top:3px}}", "table.pile td+td{margin-top:3px}table.pile td[data-t]::before{content:attr(data-t) \"\\\\a0: \";color:var(--second)}}"),
    ("    t = \"\".join(f\"<th{c(i)}>{h}</th>\" for i, h in enumerate(entetes))\n", "    t = \"\".join(f\"<th{c(i)}>{h}</th>\" for i, h in enumerate(entetes)); d = lambda i: f' data-t=\"{entetes[i]}\"' if i and \"pile\" in classe else \"\"  # titre de colonne repris devant la valeur sur telephone\n"),
    ("f'<td{c(i) or (\" class=fort\" if i == 0 else \"\")}>{v}</td>'", "f'<td{c(i) or (\" class=fort\" if i == 0 else \"\")}{d(i)}>{v}</td>'"),
])
corrige("faire_plan_study.py", [
    ('f"Livraison&nbsp;{n}") for a, b, c, d, n in SY]', 'str(n)) for a, b, c, d, n in SY]'),
    ('<summary><b>Voir les 46 valeurs</b><span>du décrochage à l\'oxygène</span></summary>', '<summary><b>Voir les 46 valeurs</b></summary>'),
])
