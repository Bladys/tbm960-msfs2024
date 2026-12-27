import sys, pymupdf
d = pymupdf.open(sys.argv[1])
print("pages", len(d), d.metadata)
for i, p in enumerate(d):
    print("=== page", i+1, p.rect)
    t = p.get_text().strip()
    print(t[:3000])
    for im in p.get_images(full=True):
        print("   image", im[0], im[2], "x", im[3], im[8])
