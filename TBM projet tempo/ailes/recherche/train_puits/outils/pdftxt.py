import sys, warnings
warnings.filterwarnings("ignore")
import pymupdf
for p in sys.argv[1:]:
    d=pymupdf.open(p); print("=====",p.split("\\")[-1],d.page_count,d.metadata.get("title"))
    for i,pg in enumerate(d):
        print("--- p",i+1); print(pg.get_text())
