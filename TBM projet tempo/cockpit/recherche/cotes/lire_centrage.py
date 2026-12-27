import pymupdf, re
d = pymupdf.open("H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf"); print(len(d))
for i in list(range(60, 100)) + list(range(560, 620)):
    t = d[i].get_text()
    if re.search(r"aerodynamic chord|M\.A\.C|MAC|in % of", t): print("=== pdf", i + 1, "|", re.sub(r"\s*\n\s*", " | ", t)[:900])
