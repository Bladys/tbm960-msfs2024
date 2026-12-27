# Liste (et sort) les images contenues dans un PDF public. Usage : images_pdf.py fichier prefixe min_px [sortir]
import sys, pymupdf
src, pref, mini = sys.argv[1], sys.argv[2], int(sys.argv[3])
sortir = len(sys.argv) > 4
dest = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/travail/web/images_guide/"
doc = pymupdf.open(src)
vus = set()
for n, page in enumerate(doc, 1):
    for im in page.get_images(full=True):
        x = im[0]
        if x in vus or im[2] < mini: continue
        vus.add(x)
        print(n, x, im[2], im[3], im[5], im[8])
        if sortir:
            try:
                pix = pymupdf.Pixmap(doc, x)
                if pix.colorspace is None or pix.colorspace.n != 3: pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
                if pix.alpha: pix = pymupdf.Pixmap(pix, 0)
                pix.save(f"{dest}{pref}_p{n}_x{x}.png")
            except Exception as e:
                print("   echec", x, e)
