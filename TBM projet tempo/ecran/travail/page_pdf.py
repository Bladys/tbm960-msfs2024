# Rend une page du manuel en image (lecture seule) : page_pdf.py page sortie.png [dpi]
import sys, pymupdf
doc = pymupdf.open("H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf")
p = int(sys.argv[1]); dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 110
doc[p - 1].get_pixmap(dpi=dpi).save(sys.argv[2]); print(p, sys.argv[2])
