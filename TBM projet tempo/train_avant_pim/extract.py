import sys, fitz, io
src, dst = sys.argv[1], sys.argv[2]
d = fitz.open(src)
print("pages", len(d), d.metadata)
with io.open(dst, "w", encoding="utf-8") as f:
    for i, p in enumerate(d):
        f.write("\n===== p%d =====\n" % (i+1))
        f.write(p.get_text())
toc = d.get_toc()
print("toc entries", len(toc))
with io.open(dst + ".toc.txt", "w", encoding="utf-8") as f:
    for l, t, pg in toc:
        f.write("%s%s | p%d\n" % ("  "*(l-1), t, pg))
