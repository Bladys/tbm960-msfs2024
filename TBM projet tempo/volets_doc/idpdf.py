import sys, glob, os, warnings
warnings.filterwarnings("ignore")
import pymupdf as fitz
fitz.TOOLS.mupdf_display_errors(False)
for f in sorted(glob.glob(sys.argv[1]+"/*.pdf"), key=os.path.getsize, reverse=True):
    try:
        d=fitz.open(f); t=''
        for i in range(min(3,len(d))): t+=d[i].get_text()
        t=' '.join(t.split())[:110]
        print("%-50s %7d KB %4d p  %s"%(os.path.basename(f), os.path.getsize(f)//1024, len(d), t.encode('ascii','replace').decode()))
    except Exception as e:
        print(os.path.basename(f), 'ERR', e)
