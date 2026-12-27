import sys, pymupdf
src, n, x0, y0, x1, y1, dpi, out = sys.argv[1], int(sys.argv[2]), *[float(v) for v in sys.argv[3:7]], int(sys.argv[7]), sys.argv[8]
d = pymupdf.open(src); p = d[n-1]
pix = p.get_pixmap(dpi=dpi, clip=pymupdf.Rect(x0, y0, x1, y1)); pix.save(out); print(out, pix.width, pix.height)
