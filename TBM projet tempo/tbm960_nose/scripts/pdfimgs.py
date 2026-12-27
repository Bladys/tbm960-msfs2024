import sys
sys.path.append(r"C:\Users\Rays\AppData\Roaming\Python\Python315\site-packages")
import pymupdf
# usage: pdfimgs.py in.pdf outprefix pages
d = pymupdf.open(sys.argv[1])
for s in sys.argv[3].split(","):
    n = int(s)
    p = d[n - 1]
    for k, im in enumerate(p.get_images(full=True)):
        xref = im[0]
        info = d.extract_image(xref)
        rects = p.get_image_rects(xref)
        fn = "%s_p%03d_%d.%s" % (sys.argv[2], n, k, info["ext"])
        open(fn, "wb").write(info["image"])
        print(fn, info["width"], info["height"], "smask", im[1], [tuple(round(v, 1) for v in r) for r in rects][:3])
