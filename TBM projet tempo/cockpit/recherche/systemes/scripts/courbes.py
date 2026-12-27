# Lit les traces vectoriels d'une page (courbes des figures) : couleur, epaisseur, points
import warnings; warnings.filterwarnings("ignore")
import fitz, sys
P=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf"
d=fitz.open(P); n=int(sys.argv[1]); filt=sys.argv[2] if len(sys.argv)>2 else ""
pg=d[n-1]
for x in pg.get_drawings():
    col=x.get("color"); 
    if col is None: col=x.get("fill")
    c="".join("%02x"%round(v*255) for v in col) if col else "-"
    if filt and c!=filt: continue
    pts=[]
    for it in x["items"]:
        if it[0]=="l": pts+= [it[1],it[2]]
        elif it[0]=="c": pts+=[it[1],it[4]]
        elif it[0]=="re": pts+=[it[1].tl,it[1].br]
        elif it[0]=="qu": pts+=[it[1].ul,it[1].lr]
    s=[]
    for p in pts:
        t=(round(p.x,1),round(p.y,1))
        if not s or s[-1]!=t: s.append(t)
    print(c,x["type"],x.get("width"),s[:14], "..." if len(s)>14 else "")
print([ (round(w[0]),round(w[1]),w[4]) for w in pg.get_text("words") if w[4].replace(",","").replace("-","").isdigit()])
