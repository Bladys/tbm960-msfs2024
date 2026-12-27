import sys, warnings
warnings.filterwarnings("ignore")
import pymupdf as fitz
d=fitz.open(sys.argv[1]); p=d[583]
clip=fitz.Rect(84,173,197,250)
pm=p.get_pixmap(matrix=fitz.Matrix(16,16),clip=clip); pm.save(sys.argv[2]); print(pm.width,pm.height)
xs=[]
for g in p.get_drawings():
    r=g["rect"]
    if r.x0>84 and r.x1<197 and r.y0>173 and r.y1<250:
        xs.append((round(r.x0,2),round(r.y0,2),round(r.x1,2),round(r.y1,2),len(g["items"]),g.get("width")))
for t in sorted(xs)[:80]: print(t)
