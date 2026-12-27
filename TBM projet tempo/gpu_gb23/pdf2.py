import sys, warnings; warnings.filterwarnings("ignore")
import pymupdf as fitz
d = fitz.open("gpu_gb23/refs/guinault_550MGB23_fiche.pdf")
def coupe(p, r, dpi, nom): x = d[p].get_pixmap(dpi=dpi, clip=fitz.Rect(*r)); x.save("gpu_gb23/refs/" + nom); print(nom, x.width, x.height)
k = 595 / 910.
coupe(0, (38 * k, 230 * k, 470 * k, 530 * k), 420, "photo_gb23.png"); coupe(0, (485 * k, 1095 * k, 672 * k, 1236 * k), 420, "photo_helico.png")
coupe(1, (165 * k, 795 * k, 725 * k, 1000 * k), 420, "plan_gb23.png")
