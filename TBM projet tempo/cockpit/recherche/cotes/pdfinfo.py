import sys, warnings; warnings.filterwarnings("ignore")
import pymupdf as fitz
d = fitz.open(sys.argv[1]); print("pages", len(d), d.metadata.get("title"))
pat = [w.lower() for w in sys.argv[3:]]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 0
for i, p in enumerate(d):
    t = p.get_text()
    if not pat: print("=== p", i + 1, p.rect, len(t), "img", len(p.get_images()), "trace", len(p.get_cdrawings()) if n == 1 else ""); print(t[:3000] if n != 2 else "")
    else:
        for k, l in enumerate(t.split("\n")):
            if any(w in l.lower() for w in pat): print("p%d:%d %s" % (i + 1, k, l.strip()[:220]))
