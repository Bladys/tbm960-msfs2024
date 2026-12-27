import fitz,sys
d=fitz.open(sys.argv[1])
for p in [int(x) for x in sys.argv[2].split(',')]:
    pg=d[p-1]
    dr=pg.get_drawings()
    im=pg.get_images(full=True)
    print('page',p,'rect',pg.rect,'drawings',len(dr),'images',[(i[0],i[2],i[3],i[8]) for i in im])
    n=0
    for x in dr:
        n+=len(x['items'])
    print('  items',n)
    for i in im:
        for r in pg.get_image_rects(i[0]): print('   img rect',i[0],r)
