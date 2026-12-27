import pymupdf as fitz, sys, glob, os, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding="utf-8")
base=r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\tool-results"
for f in sys.argv[1:]:
    d=fitz.open(os.path.join(base,f)); print("=====",f,len(d))
    for i,p in enumerate(d):
        print("--- p",i+1); print(p.get_text())
