import sys, pymupdf
d = pymupdf.open(sys.argv[1]); p = d[int(sys.argv[2])-1]
x0,y0,x1,y1 = [float(v) for v in sys.argv[3:7]]
n = 0
for k, dr in enumerate(p.get_drawings()):
    for it in dr["items"]:
        if it[0] == "l": pts = [it[1], it[2]]
        elif it[0] == "c": pts = list(it[1:5])
        elif it[0] == "re": r = it[1]; pts = [r.tl, r.br]
        elif it[0] == "qu": q = it[1]; pts = [q.ul, q.ur, q.lr, q.ll]
        else: continue
        if all(x0 <= q.x <= x1 and y0 <= q.y <= y1 for q in pts):
            n += 1
            print(k, it[0], "w=%.2f" % (dr.get("width") or 0), "col", tuple(round(c,2) for c in (dr.get("color") or ())), "fill", tuple(round(c,2) for c in (dr.get("fill") or ())), " ".join("(%.2f,%.2f)" % (q.x, q.y) for q in pts))
print(n)
