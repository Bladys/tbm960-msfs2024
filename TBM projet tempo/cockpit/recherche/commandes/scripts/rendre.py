# Rend en PNG 300 ppp les pages de figures du manuel TBM 960 (lecture seule du PDF)
import sys, os, json
import fitz
PDF, OUT = sys.argv[1], sys.argv[2]
DPI = 300
pages = [int(x) for x in sys.argv[3].split(",")]
doc = fitz.open(PDF)
info = {}
for p in pages:
    pg = doc[p-1]
    pix = pg.get_pixmap(dpi=DPI, colorspace=fitz.csRGB)
    f = os.path.join(OUT, f"pim_p{p:03d}.png")
    pix.save(f)
    info[p] = dict(w=pix.width, h=pix.height, rect=[round(v,1) for v in pg.rect],
                   nb_images=len(pg.get_images()), nb_traces=len(pg.get_drawings()))
    print(p, info[p])
json.dump(info, open(os.path.join(OUT, "_pages.json"), "a"), indent=0)
