# Mesure vectorielle de la figure VR (p351) : traits, textes et positions
import fitz, sys
doc = fitz.open(r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf")
p = doc[350]
for w in p.get_text("words"):
    print(round(w[0],1), round(w[1],1), w[4], end=" | ")
print()
n=0
for d in p.get_drawings():
    for it in d["items"]:
        if it[0]=="l":
            a,b=it[1],it[2]
            print("L", round(a.x,1), round(a.y,1), round(b.x,1), round(b.y,1), d.get("color"), d.get("width")); n+=1
        elif it[0]=="c":
            print("C", [ (round(q.x,1), round(q.y,1)) for q in it[1:]], d.get("color")); n+=1
        if n>160: break
    if n>160: break
pix = p.get_pixmap(matrix=fitz.Matrix(1.6,1.6)); pix.save(r"H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/systemes/img/vr_p351.png")
print(len(p.get_images()))
