import warnings; warnings.filterwarnings("ignore")
import fitz, sys, collections
P=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf"
d=fitz.open(P)
for n in [int(x) for x in sys.argv[1:]]:
    pg=d[n-1]
    print("=== p",n, pg.rect)
    c=collections.Counter()
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines",[]):
            for s in l["spans"]:
                c[(s["color"],s["font"],round(s["size"],1))]+=1
                if s["color"]!=0 or "Bold" in s["font"] and s["size"]<9.0:
                    print(hex(s["color"]), s["font"], round(s["size"],1), [round(v) for v in s["bbox"]], repr(s["text"][:80]))
    dr=pg.get_drawings()
    cc=collections.Counter((str(x.get("fill")),x["type"]) for x in dr)
    print("dessins",len(dr),cc.most_common(12))
