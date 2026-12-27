import sys
sys.path.append(r"C:\Users\Rays\AppData\Roaming\Python\Python315\site-packages")
import pymupdf, io
# usage: pdftext.py in.pdf out.txt
d = pymupdf.open(sys.argv[1])
with io.open(sys.argv[2], "w", encoding="utf-8") as o:
    for i, p in enumerate(d):
        o.write("\n=====PDFPAGE %d=====\n" % (i + 1))
        o.write(p.get_text("text", sort=True))
print(len(d), "pages")
