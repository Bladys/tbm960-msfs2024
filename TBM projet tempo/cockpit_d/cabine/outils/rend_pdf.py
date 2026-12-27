# Rend un PDF public en images et sort son texte. Usage : rend_pdf.py fichier.pdf prefixe dpi [pages...]
import sys, pymupdf, os
src, pref, dpi = sys.argv[1], sys.argv[2], int(sys.argv[3])
dest = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/travail/web/"
doc = pymupdf.open(src)
print("pages", len(doc), doc.metadata.get("title"), doc.metadata.get("creationDate"))
pages = [int(p) for p in sys.argv[4:]] or range(1, len(doc)+1)
for n in pages:
    page = doc[n-1]
    pix = page.get_pixmap(dpi=dpi)
    pix.save(f"{dest}{pref}_p{n}.png")
    print("---- page", n, page.rect, pix.width, pix.height, "images", len(page.get_images()))
    print(page.get_text())
