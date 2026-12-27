# vr_masse.py : echelle VR / masse de la page 351, mesuree sur les traits du dessin
import warnings; warnings.filterwarnings('ignore')
import pymupdf
doc=pymupdf.open(r'H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf')
p=doc[350]
ws=[(round((w[0]+w[2])/2,1),round((w[1]+w[3])/2,1),w[4]) for w in p.get_text('words') if 60<w[1]<300]
print(ws)
seg=[]
for d in p.get_drawings():
    for it in d['items']:
        if it[0]=='l': seg.append((round(it[1].x,2),round(it[1].y,2),round(it[2].x,2),round(it[2].y,2)))
        elif it[0]=='re':
            r=it[1]; seg.append(('re',round(r.x0,2),round(r.y0,2),round(r.x1,2),round(r.y1,2)))
v=[s for s in seg if s[0]!='re' and abs(s[0]-s[2])<.3 and abs(s[1]-s[3])<30]
v.sort(key=lambda s:(round(s[1]),s[0]))
print(len(seg),len(v))
for s in v: print(s, round(abs(s[3]-s[1]),1))
