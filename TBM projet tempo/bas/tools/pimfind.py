import sys, fitz
d=fitz.open(sys.argv[1]); out=sys.argv[2]
keys=['Three View Drawing','NOSE LANDING GEAR','nose gear','Nose gear']
hits={}
for i in range(len(d)):
    t=d[i].get_text()
    for k in keys:
        if k in t: hits.setdefault(k,[]).append(i+1)
for k in keys: print(k,hits.get(k))
for p in hits.get('Three View Drawing',[])[-2:]:
    pg=d[p-1]; print(p,pg.rect, 'images',[(im[0],im[2],im[3]) for im in pg.get_images()], 'drawings',len(pg.get_drawings()))
    pix=pg.get_pixmap(dpi=300); pix.save(out+'/pim_p%d.png'%p)
