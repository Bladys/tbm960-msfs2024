# liste les traits vectoriels d'une page PDF dans un cadre : vecteurs.py src page x0 y0 x1 y1 (points PDF)
import sys, warnings
warnings.filterwarnings("ignore")
import fitz
src, n = sys.argv[1], int(sys.argv[2])
b = fitz.Rect(*[float(v) for v in sys.argv[3:7]])
p = fitz.open(src)[n-1]
k = 0
for g in p.get_drawings():
    if not fitz.Rect(g["rect"]).intersects(b): continue
    for it in g["items"]:
        if it[0] == "l":
            print("L", *[round(v,2) for v in (it[1].x,it[1].y,it[2].x,it[2].y)], "ep", g.get("width"))
        elif it[0] == "c":
            print("C", *[round(v,2) for q in it[1:5] for v in (q.x,q.y)], "ep", g.get("width"))
        elif it[0] == "re":
            r = it[1]; print("R", *[round(v,2) for v in (r.x0,r.y0,r.x1,r.y1)])
        k += 1
print(k)
