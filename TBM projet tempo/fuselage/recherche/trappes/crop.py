import sys, fitz
# crop.py pdf out.png page dpi x0 y0 x1 y1 (fractions of the page)
pdf, out, n, dpi = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
f = [float(v) for v in sys.argv[5:9]]
doc = fitz.open(pdf)
p = doc[n-1]
r = p.rect
clip = fitz.Rect(r.x0+f[0]*r.width, r.y0+f[1]*r.height, r.x0+f[2]*r.width, r.y0+f[3]*r.height)
pm = p.get_pixmap(dpi=dpi, clip=clip)
pm.save(out)
print(out, pm.width, pm.height)
