import sys
src, out = sys.argv[1], sys.argv[2]
try:
    import fitz
    d = fitz.open(src)
    p = d[0]
    print('page', p.rect, 'images', p.get_images(full=True))
    # render only the two small photos, large
    m = fitz.Matrix(6, 6)
    p.get_pixmap(matrix=m, clip=fitz.Rect(0, 130, 145, 250)).save(out + '/lampA.png')
    p.get_pixmap(matrix=m, clip=fitz.Rect(140, 130, 292, 250)).save(out + '/lampB.png')
    print('ok fitz')
except Exception as e:
    print('fitz failed', e)
    try:
        import pypdf
        r = pypdf.PdfReader(src)
        for i, im in enumerate(r.pages[0].images):
            open(f'{out}/im{i}_{im.name}', 'wb').write(im.data)
            print(i, im.name, len(im.data))
    except Exception as e2:
        print('pypdf failed', e2)
