# rend une page PDF en png : rendu.py src page zoom dst [x0 y0 x1 y1 en fraction]
import sys, warnings
warnings.filterwarnings("ignore")
import fitz
src, n, z, dst = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
d = fitz.open(src); p = d[n-1]; r = p.rect
clip = None
if len(sys.argv) > 5:
    a = [float(v) for v in sys.argv[5:9]]
    clip = fitz.Rect(r.x0+a[0]*r.width, r.y0+a[1]*r.height, r.x0+a[2]*r.width, r.y0+a[3]*r.height)
m = p.get_pixmap(matrix=fitz.Matrix(z,z), clip=clip)
m.save(dst); print(m.width, m.height, r)
