import sys, pymupdf
d = pymupdf.open(sys.argv[1]); p = d[int(sys.argv[2])-1]
for im in p.get_image_info(xrefs=True):
    b = im["bbox"]; print(im["xref"], im["width"], im["height"], [round(v,2) for v in b], "px/pt %.3f %.3f" % (im["width"]/(b[2]-b[0]), im["height"]/(b[3]-b[1])))
