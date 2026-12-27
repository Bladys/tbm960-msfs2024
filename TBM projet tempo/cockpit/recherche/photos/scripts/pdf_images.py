# extrait les images d'une liste de pages : pdf_images.py fichier.pdf dossier min_largeur p1 p2 ...
import sys, pymupdf
d = pymupdf.open(sys.argv[1]); mn = int(sys.argv[3]); vus = set()
for p in sys.argv[4:]:
    p = int(p)
    for im in d[p-1].get_images(full=True):
        x, w, h = im[0], im[2], im[3]
        if x in vus or w < mn: continue
        vus.add(x)
        try:
            pm = pymupdf.Pixmap(d, x)
            if pm.colorspace is None: continue
            if pm.colorspace.n > 3 or pm.alpha: pm = pymupdf.Pixmap(pymupdf.csRGB, pm)
            if pm.alpha: pm = pymupdf.Pixmap(pm, 0)
            f = "%s/p%03d_x%d_%dx%d.png" % (sys.argv[2], p, x, w, h); pm.save(f); print(f)
        except Exception as e: print("echec", p, x, e)
