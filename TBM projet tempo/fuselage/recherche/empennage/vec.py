# vec.py pdf page x0 x1 y0 y1 : list vector paths inside a window (points)
import sys, warnings
warnings.filterwarnings("ignore")
import fitz, json
d=fitz.open(sys.argv[1]); p=d[int(sys.argv[2])-1]
x0,x1,y0,y1=[float(v) for v in sys.argv[3:7]]
out=[]
for i,g in enumerate(p.get_drawings()):
    r=g["rect"]
    if r.x0<x0 or r.x1>x1 or r.y0<y0 or r.y1>y1: continue
    its=[]
    for it in g["items"]:
        if it[0]=="l": its.append(("l",(it[1].x,it[1].y),(it[2].x,it[2].y)))
        elif it[0]=="c": its.append(("c",)+tuple((q.x,q.y) for q in it[1:5]))
        elif it[0]=="re": its.append(("re",(it[1].x0,it[1].y0),(it[1].x1,it[1].y1)))
        else: its.append((it[0],))
    out.append(dict(i=i,type=g["type"],w=g.get("width"),col=g.get("color"),fill=g.get("fill"),rect=[round(v,2) for v in r],n=len(its),items=its))
json.dump(out,open(sys.argv[7],"w"))
for o in out: print(o["i"],o["type"],o["w"],o["rect"],o["n"],"stroke" if o["col"] else "", o["fill"] and [round(v,2) for v in o["fill"]])
