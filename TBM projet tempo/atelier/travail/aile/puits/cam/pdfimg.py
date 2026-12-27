import fitz, sys, os
B=r"H:\TBM 980\TBM 960\TBM projet tempo\ailes\recherche\train_puits"
def go(p, nom):
    d=fitz.open(p)
    print(nom, d.page_count, d.metadata.get('title'))
    for i,pg in enumerate(d):
        t=pg.get_text()
        print('--- page',i+1); print(t[:6000])
        for k,im in enumerate(pg.get_images(full=True)):
            x=d.extract_image(im[0]); print('image',k,x['width'],x['height'],x['ext'],len(x['image']))
            open(os.path.join(B,'images',f'{nom}_p{i+1}_{k}.{x["ext"]}'),'wb').write(x['image'])
go(sys.argv[1], sys.argv[2])
