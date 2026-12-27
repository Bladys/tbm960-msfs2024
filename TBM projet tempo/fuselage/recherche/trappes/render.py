import sys, fitz
pdf, out, dpi = sys.argv[1], sys.argv[2], int(sys.argv[3])
doc = fitz.open(pdf)
for a in sys.argv[4:]:
    n = int(a)
    p = doc[n-1]
    pm = p.get_pixmap(dpi=dpi)
    pm.save(f"{out}/p{n:03d}_{dpi}.png")
    print(n, pm.width, pm.height, len(p.get_images()), len(p.get_drawings()))
