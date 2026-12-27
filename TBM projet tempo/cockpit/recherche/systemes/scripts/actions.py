# Extrait des sections 3, 3A et 4 toutes les lignes "N - organe ....... action"
import re, sys, collections, os
base = r"H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/systemes/txt/"
fichiers = [("3", "s3_urgences.txt"), ("3A", "s3a_anormal.txt"), ("4", "s4_normal.txt")]
rows = []
pat = re.compile(r"^\s*(?:(\d+)\s*-\s*|-\s*\|?\s*)?(.+?)\s*\.{4,}\s*(.*)$")
for sec, f in fichiers:
    page = 0
    titre = ""
    for l in open(base + f, encoding="utf-8"):
        l = l.rstrip("\n")
        m = re.match(r"=+ p(\d+) =+", l)
        if m:
            page = int(m.group(1)); continue
        l2 = re.sub(r"\s+", " ", l).strip()
        m = pat.match(l2)
        if m and page:
            organe = m.group(2).strip(" -|►")
            act = m.group(3).strip()
            if len(organe) < 2: continue
            rows.append((sec, page, organe, act))
out = base + "actions.tsv"
with open(out, "w", encoding="utf-8") as g:
    g.write("section\tpage\torgane\taction\n")
    for r in rows: g.write("\t".join(map(str, r)) + "\n")
print(len(rows), "lignes ->", out)
c = collections.Counter(re.sub(r"\s*(switch|selector|pushbutton|breaker|breakers|rheostat|lights?|knob)$", "", r[2], flags=re.I).upper() for r in rows)
for k, v in c.most_common(230):
    print(v, k[:70], end=" ; ")
