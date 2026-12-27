import sys
sys.path.append(r"C:\Users\Rays\AppData\Roaming\Python\Python315\site-packages")
import pymupdf
# usage: pdfpng.py in.pdf outprefix zoom pages(comma list, 1-based) [x0 y0 x1 y1 fractions]
d = pymupdf.open(sys.argv[1])
z = float(sys.argv[3])
clipf = [float(v) for v in sys.argv[5:9]] if len(sys.argv) >= 9 else None
for s in sys.argv[4].split(","):
    n = int(s)
    p = d[n - 1]
    r = p.rect
    clip = None
    if clipf:
        clip = pymupdf.Rect(r.x0 + r.width * clipf[0], r.y0 + r.height * clipf[1], r.x0 + r.width * clipf[2], r.y0 + r.height * clipf[3])
    pm = p.get_pixmap(matrix=pymupdf.Matrix(z, z), clip=clip)
    fn = "%s_p%03d.png" % (sys.argv[2], n)
    pm.save(fn)
    print(fn, pm.width, pm.height)
