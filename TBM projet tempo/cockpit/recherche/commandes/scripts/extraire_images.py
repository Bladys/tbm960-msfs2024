# Extrait les images matricielles natives des pages de figures (résolution d'origine)
import sys, os, fitz
PDF, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
doc = fitz.open(PDF)
for p in [int(x) for x in sys.argv[3].split(",")]:
    pg = doc[p-1]
    for i, im in enumerate(pg.get_images(full=True)):
        xref = im[0]
        d = doc.extract_image(xref)
        rects = pg.get_image_rects(xref)
        f = os.path.join(OUT, f"natif_p{p:03d}_{i}.{d['ext']}")
        open(f, "wb").write(d["image"])
        print(p, xref, d["width"], d["height"], d["ext"], [tuple(round(v,1) for v in r) for r in rects])
