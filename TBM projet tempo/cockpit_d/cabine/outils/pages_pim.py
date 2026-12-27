# Rend en image des pages du manuel officiel, pour lecture.
import sys, pymupdf
doc = pymupdf.open("H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf")
dest = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/travail/pim/"
dpi = int(sys.argv[1])
for p in sys.argv[2:]:
    n = int(p)
    page = doc[n-1]
    pix = page.get_pixmap(dpi=dpi)
    pix.save(f"{dest}p{n}.png")
    print(n, page.rect, pix.width, pix.height, len(page.get_drawings()), len(page.get_images()))
