# Releve tous les textes en couleur du manuel (messages CAS, renvois...) -> txt/cas_couleurs.tsv
import warnings; warnings.filterwarnings("ignore")
import fitz, collections, re
P=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf"
O=r"H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/systemes/txt/cas_couleurs.tsv"
d=fitz.open(P)
tot=collections.Counter(); where=collections.defaultdict(lambda: collections.defaultdict(list))
for i,pg in enumerate(d):
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines",[]):
            for s in l["spans"]:
                t=re.sub(r"\s+"," ",s["text"]).strip()
                if not t: continue
                c="%06x"%s["color"]; tot[(c,"B" if "Bold" in s["font"] else "n")]+=1
                if c!="000000" and "Bold" in s["font"]:
                    p=where[c][t]
                    if not p or p[-1]!=i+1: p.append(i+1)
print(tot.most_common(40))
with open(O,"w",encoding="utf8") as f:
    for c in sorted(where):
        for t in sorted(where[c]):
            f.write(c+"\t"+t+"\t"+",".join(map(str,where[c][t]))+"\n")
