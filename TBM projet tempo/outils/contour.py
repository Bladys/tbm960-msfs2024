import sys, json, fitz, numpy as np
doc = fitz.open(sys.argv[1])
page = doc[211]
dr = page.get_drawings()
print("nb dessins", len(dr))
for i in (25, 51):
    d = dr[i]
    items = d["items"]
    print(i, d["rect"], len(items), d.get("width"), d.get("color"), d.get("fill"))
    pts = []
    chains = []
    cur = []
    last = None
    for it in items:
        if it[0] == "l":
            a, b = it[1], it[2]
            if last is None or abs(a.x-last.x) > 0.02 or abs(a.y-last.y) > 0.02:
                if cur: chains.append(cur)
                cur = [(a.x, a.y)]
            cur.append((b.x, b.y)); last = b
        else:
            print("autre", it[0])
    if cur: chains.append(cur)
    print("chaines", len(chains))
    for k, c in enumerate(chains):
        c = np.array(c)
        L = np.hypot(*np.diff(c, axis=0).T).sum()
        print("  ", k, len(c), "x", c[:,0].min().round(1), c[:,0].max().round(1), "y", c[:,1].min().round(1), c[:,1].max().round(1), "L", L.round(1))
    json.dump([np.array(c).tolist() for c in chains], open(f"refs/contour_{i}.json", "w"))
