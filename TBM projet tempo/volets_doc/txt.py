import sys, warnings
warnings.filterwarnings("ignore")
import pymupdf as fitz
for f in sys.argv[1:]:
    d=fitz.open(f)
    print("#######", f, len(d), "pages")
    for i,p in enumerate(d):
        t=p.get_text()
        print("--- page", i+1, "imgs", len(p.get_images()))
        print(t)
