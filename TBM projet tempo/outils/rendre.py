import sys, os, pymupdf
doc = pymupdf.open(sys.argv[1]); out = sys.argv[2]; dpi = int(sys.argv[3]); os.makedirs(out, exist_ok=True)
for a in sys.argv[4:]:
    n = int(a); pix = doc[n-1].get_pixmap(dpi=dpi); pix.save(os.path.join(out, f'p{n:03d}.png')); print(n, pix.width, pix.height)
