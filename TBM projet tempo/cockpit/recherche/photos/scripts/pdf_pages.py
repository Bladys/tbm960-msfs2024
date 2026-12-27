# rend des pages : pdf_pages.py fichier.pdf dossier dpi p1 p2 ...
import sys, pymupdf
d = pymupdf.open(sys.argv[1]); dpi = int(sys.argv[3])
ps = [int(x) for x in sys.argv[4:]] or range(1, len(d)+1)
for p in ps:
    d[p-1].get_pixmap(dpi=dpi).save("%s/p%03d.png" % (sys.argv[2], p))
