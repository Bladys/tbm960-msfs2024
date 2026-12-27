# traces.py page : liste les traces vectoriels d'une page (segments, courbes) avec leur couleur
import sys, warnings
warnings.filterwarnings('ignore')
import pymupdf
doc=pymupdf.open(r'H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf')
n=int(sys.argv[1]); p=doc[n-1]
mini=float(sys.argv[2]) if len(sys.argv)>2 else 0
print('images',[ (im[0],im[2],im[3],im[8]) for im in p.get_images()])
for i,d in enumerate(p.get_drawings()):
    r=d['rect']
    if max(r.width,r.height)<mini: continue
    it=d['items']
    s=[]
    for k in it[:40]:
        if k[0]=='l': s.append('L(%.1f,%.1f)-(%.1f,%.1f)'%(k[1].x,k[1].y,k[2].x,k[2].y))
        elif k[0]=='c': s.append('C'+'-'.join('(%.1f,%.1f)'%(q.x,q.y) for q in k[1:5]))
        elif k[0]=='re': s.append('R(%.1f,%.1f,%.1f,%.1f)'%tuple(k[1]))
        else: s.append(k[0])
    print(i,d['type'],'col',d.get('color'),'fill',d.get('fill'),'w',d.get('width'),'dash',d.get('dashes'),'n',len(it),' '.join(s)[:900])
