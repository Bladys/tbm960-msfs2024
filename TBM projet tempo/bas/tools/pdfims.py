import sys,fitz,os
out=sys.argv[1]
for spec in sys.argv[2:]:
    p,pg=spec.rsplit('@',1); d=fitz.open(p); tag=os.path.basename(p)[-10:-4]
    for n in pg.split(','):
        n=int(n)
        for k,im in enumerate(d[n].get_images(full=True)):
            x=d.extract_image(im[0])
            if x['width']<500: continue
            f=os.path.join(out,'%s_p%d_%d.%s'%(tag,n+1,k,x['ext'])); open(f,'wb').write(x['image'])
            print(os.path.basename(f),x['width'],x['height'],len(x['image']))
