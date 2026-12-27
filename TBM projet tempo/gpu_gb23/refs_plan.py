import pymupdf as fitz
d = fitz.open("gpu_gb23/refs/guinault_550MGB23_fiche.pdf"); k = 595 / 910.
x = d[1].get_pixmap(dpi=420, clip=fitz.Rect(165 * k, 772 * k, 725 * k, 1000 * k)); x.save("gpu_gb23/refs/plan_gb23.png"); print(x.width, x.height)
