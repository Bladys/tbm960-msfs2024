import sys, warnings; warnings.filterwarnings("ignore")
import pymupdf as fitz
d = fitz.open(sys.argv[1]); print(len(d), "pages")
for i, p in enumerate(d):
    t = p.get_text()
    if "315" in t: print("---- page", i + 1, p.rect, "images", len(p.get_images())); print(" / ".join(t.split("\n"))[:1500])
if len(sys.argv) > 3:
    for i in map(int, sys.argv[3].split(",")): d[i - 1].get_pixmap(dpi=170).save(sys.argv[2] + "/p%02d.png" % i)
