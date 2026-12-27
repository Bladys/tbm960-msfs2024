import sys, pymupdf
src, n = sys.argv[1], int(sys.argv[2])
d = pymupdf.open(src); p = d[n-1]
for img in p.get_images(full=True):
    for r in p.get_image_rects(img[0]):
        print("IMAGE xref", img[0], "px", img[2], img[3], "rect", [round(v,3) for v in r])
for i, g in enumerate(p.get_drawings()):
    items = []
    for it in g["items"]:
        if it[0] == "l":
            items.append("L(%.2f,%.2f)-(%.2f,%.2f)" % (it[1].x, it[1].y, it[2].x, it[2].y))
        elif it[0] == "c":
            items.append("C(%.2f,%.2f)..(%.2f,%.2f)" % (it[1].x, it[1].y, it[4].x, it[4].y))
        elif it[0] == "re":
            r = it[1]; items.append("RE(%.2f,%.2f,%.2f,%.2f)" % (r.x0, r.y0, r.x1, r.y1))
        else:
            items.append(it[0])
    r = g["rect"]
    print(i, g["type"], "w", g.get("width"), "fill", g.get("fill"), "col", g.get("color"), "rect(%.2f,%.2f,%.2f,%.2f)" % (r.x0, r.y0, r.x1, r.y1), " ".join(items[:6]), ("... +%d" % (len(items)-6)) if len(items) > 6 else "")
for b in p.get_text("dict")["blocks"]:
    for l in b.get("lines", []):
        t = "".join(s["text"] for s in l["spans"]).strip()
        if t: print("TEXT", [round(v,1) for v in l["bbox"]], "dir", l["dir"], repr(t))
