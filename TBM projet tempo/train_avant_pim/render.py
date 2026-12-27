import sys, os, pymupdf
src, out, dpi = sys.argv[1], sys.argv[2], int(sys.argv[3])
pages = [int(x) for x in sys.argv[4].split(",")]
d = pymupdf.open(src)
for n in pages:
    p = d[n-1]
    pix = p.get_pixmap(dpi=dpi)
    fn = os.path.join(out, "p%03d_%d.png" % (n, dpi))
    pix.save(fn)
    imgs = p.get_images(full=True)
    dr = p.get_drawings()
    print(n, p.rect, pix.width, pix.height, "images:", [(i[2], i[3], i[8]) for i in imgs], "vector paths:", len(dr))
