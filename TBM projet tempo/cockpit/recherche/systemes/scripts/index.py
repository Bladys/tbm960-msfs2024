import fitz,re,warnings
warnings.filterwarnings("ignore")
from pages import page_lignes,PDF
doc=fitz.open(PDF)
out=[]
for n in range(1,len(doc)+1):
    L=page_lignes(doc,n)
    t="\n".join(L)
    m=re.search(r"Page (\d+\.\w+\.\d+)",t)
    pg=m.group(1) if m else "?"
    corps=[l for l in L if not l.startswith("PIM") and not l.startswith("Rev.") and "Pilot's Information Manual" not in l and not l.startswith("Page ")]
    out.append(f"{n}\t{pg}\t{len(t)}\t"+" / ".join(corps[:4])[:150])
open("../txt/index.tsv","w",encoding="utf-8").write("\n".join(out))
