import warnings; warnings.filterwarnings('ignore')
import fitz,sys
for f in sys.argv[1:]:
    d=fitz.open(f)
    print('=====',f,len(d))
    for i in range(len(d)):
        t=d[i].get_text()
        tl=t.lower()
        if ('three view' in tl or 'three-view' in tl) or ('12.833' in t or '12,833' in t or '12.680' in t or '12,680' in t):
            pg=d[i]
            im=pg.get_images(full=True)
            print(' p',i+1,'rect',pg.rect.width,pg.rect.height,'drw',len(pg.get_drawings()),'img',[(x[2],x[3],x[8]) for x in im],' | ',' '.join(t.split())[:200])
