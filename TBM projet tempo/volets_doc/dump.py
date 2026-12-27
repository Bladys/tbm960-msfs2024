import sys, warnings, os
warnings.filterwarnings("ignore")
import pymupdf as fitz
fitz.TOOLS.mupdf_display_errors(False)
out=sys.argv[1]
for pair in sys.argv[2:]:
    name,f=pair.split('=',1)
    d=fitz.open(f)
    with open(os.path.join(out,name+'.txt'),'w',encoding='utf-8') as g:
        for i,p in enumerate(d):
            g.write("\n===== pdf page %d =====\n"%(i+1)); g.write(p.get_text())
    print(name,len(d))
