# rendclip.py pdf page out x0 y0 x1 y1 (fractions) maxpx
import sys, warnings
warnings.filterwarnings("ignore")
import fitz
d=fitz.open(sys.argv[1]); p=d[int(sys.argv[2])-1]; r=p.rect
f=[float(v) for v in sys.argv[4:8]]; m=int(sys.argv[8])
c=fitz.Rect(r.x0+f[0]*r.width,r.y0+f[1]*r.height,r.x0+f[2]*r.width,r.y0+f[3]*r.height)
z=m/max(c.width,c.height)
p.get_pixmap(matrix=fitz.Matrix(z,z),clip=c).save(sys.argv[3]); print(r,c,z)
