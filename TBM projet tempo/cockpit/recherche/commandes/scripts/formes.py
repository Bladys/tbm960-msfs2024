# Liste les formes vectorielles d'une page (boite, centre, genre) : formes.py PDF page x0 y0 x1 y1 taille_min taille_max
import sys, fitz
pdf,p,x0,y0,x1,y1,tmin,tmax = sys.argv[1:9]
R=fitz.Rect(float(x0),float(y0),float(x1),float(y1)); tmin=float(tmin); tmax=float(tmax)
pg=fitz.open(pdf)[int(p)-1]
vus=set(); lignes=[]
for d in pg.get_drawings():
    r=d["rect"]
    if not R.contains(fitz.Rect(r.x0,r.y0,max(r.x1,r.x0+.01),max(r.y1,r.y0+.01))): continue
    w,h=r.width,r.height
    if max(w,h)<tmin or max(w,h)>tmax: continue
    nb_c=sum(1 for it in d["items"] if it[0]=="c"); nb_l=sum(1 for it in d["items"] if it[0]=="l"); nb_re=sum(1 for it in d["items"] if it[0] in("re","qu"))
    g="rond" if nb_c>=4 and nb_l==0 and abs(w-h)<0.15*max(w,h) else ("rect" if nb_re or (nb_l>=3 and nb_c==0 ) else ("rect_arrondi" if nb_c and nb_l else "trait"))
    k=(round(r.x0,1),round(r.y0,1),round(w,1),round(h,1),g)
    if k in vus: continue
    vus.add(k)
    f=d.get("fill"); c=d.get("color")
    lignes.append((round((r.x0+r.x1)/2,1),round((r.y0+r.y1)/2,1),round(w,1),round(h,1),g,None if f is None else tuple(round(v,2) for v in f),None if c is None else tuple(round(v,2) for v in c)))
for l in sorted(lignes,key=lambda l:(l[1],l[0])): print(*l)
