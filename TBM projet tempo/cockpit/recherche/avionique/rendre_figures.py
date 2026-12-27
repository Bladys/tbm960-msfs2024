import sys
import pymupdf as fitz
D,PDF=sys.argv[1:3]
doc=fitz.open(PDF)
def r(p,clip,nom,dpi=300):
    pg=doc[p-1]
    c=fitz.Rect(*clip) if clip else None
    pm=pg.get_pixmap(dpi=dpi,clip=c)
    pm.save(f'{D}/{nom}.png'); print(nom,pm.width,pm.height)
pg=doc[751-1]; print(pg.rect)
# 170 dpi -> points : /170*72
k=72/170
r(751,(80*k,380*k,860*k,860*k),'sei_751')
r(752,(80*k,220*k,860*k,590*k),'sei_752')
for p in range(74,81): r(p,None,f'marques_{p}',120)
