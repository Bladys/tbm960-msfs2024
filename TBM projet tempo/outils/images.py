import sys, os, pymupdf
doc = pymupdf.open(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
for n in map(int, sys.argv[3:]):
    p = doc[n-1]
    print("page", n, p.rect)
    for im in p.get_image_info(xrefs=True):
        print("  ", im["xref"], im["width"], im["height"], [round(v,1) for v in im["bbox"]])
        try:
            d = doc.extract_image(im["xref"])
            f = f"{out}/p{n:03d}_{im['xref']}.{d['ext']}"
            open(f, "wb").write(d["image"]); print("     ->", f)
        except Exception as e: print("     x", e)
