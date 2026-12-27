import sys, warnings
warnings.filterwarnings("ignore")
import fitz
src, out = sys.argv[1], sys.argv[2]
d = fitz.open(src)
with open(out, "w", encoding="utf-8") as f:
    for i, p in enumerate(d):
        f.write("===== pdf page %d =====\n" % (i + 1))
        f.write(p.get_text())
print(d.page_count, "pages")
