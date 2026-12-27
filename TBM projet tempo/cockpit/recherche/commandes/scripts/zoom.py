# Agrandit une zone d'une page (coordonnées en points PDF) : zoom.py PDF page x0 y0 x1 y1 dpi sortie
import sys, fitz
pdf, p, x0, y0, x1, y1, dpi, out = sys.argv[1:9]
doc = fitz.open(pdf)
pg = doc[int(p)-1]
pix = pg.get_pixmap(dpi=int(dpi), clip=fitz.Rect(float(x0), float(y0), float(x1), float(y1)))
pix.save(out); print(out, pix.width, pix.height)
