import re
s = open("H:/TBM 980/TBM 960/PLAN_COCKPIT.html", encoding="utf-8").read(); i = s.index("logement vide"); a = s.rfind("<svg", 0, i); b = s.index("</svg>", i); v = s[a:b + 6]; print("svg", len(v), v[:260])
for m in re.finditer(r'<(rect|text|circle|path|line)\b[^>]*>(?:([^<]*)</text>)?', v):
    t = m.group(0)
    if m.group(1) == "text": print("T", re.findall(r'(?:x|y)="([\d.\-]+)"', t)[:2], m.group(2))
j = v.index("logement vide"); print("\nautour :", v[max(0, j - 1500):j + 700])
