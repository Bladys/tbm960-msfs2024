import sys, warnings
warnings.filterwarnings("ignore")
import fitz
d=fitz.open(sys.argv[1]); pre=sys.argv[2]; dpi=int(sys.argv[3])
for n in sys.argv[4:]:
    p=d[int(n)-1]
    print(n,p.rect,"drawings",len(p.get_drawings()),"images",[(i[2],i[3],i[8]) for i in p.get_images(full=True)])
    p.get_pixmap(dpi=dpi).save("%s%s.png"%(pre,n))
