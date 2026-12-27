import sys
pdf,n,z,out=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
try:
    import fitz
    d=fitz.open(pdf); p=d[n-1]; print(p.rect, "images",len(p.get_images()), "drawings", len(p.get_drawings()))
    pm=p.get_pixmap(matrix=fitz.Matrix(z,z)); pm.save(out); print(pm.width,pm.height)
except ImportError:
    import pypdfium2 as pdfium
    d=pdfium.PdfDocument(pdf); p=d[n-1]; im=p.render(scale=z).to_pil(); im.save(out); print(im.size)
