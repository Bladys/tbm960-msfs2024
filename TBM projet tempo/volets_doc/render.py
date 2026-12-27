import sys, warnings
warnings.filterwarnings("ignore")
import pymupdf as fitz
src=sys.argv[1]; out=sys.argv[2]; page=int(sys.argv[3]); z=float(sys.argv[4])
clip=None
if len(sys.argv)>5:
    clip=fitz.Rect(*[float(v) for v in sys.argv[5].split(',')])
d=fitz.open(src)
p=d[page-1]
pm=p.get_pixmap(matrix=fitz.Matrix(z,z),clip=clip,alpha=False)
pm.save(out)
print(out,pm.width,pm.height)
