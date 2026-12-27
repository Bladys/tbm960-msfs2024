import sys, warnings; warnings.filterwarnings("ignore")
import pymupdf as fitz
d = fitz.open(sys.argv[1]); o = sys.argv[2]
def c(p, r, dpi, nom):
    k = 595.276 / 497; x = d[p - 1].get_pixmap(dpi=dpi, clip=fitz.Rect(*[v * k for v in r])); x.save(o + "/" + nom); print(nom, x.width, x.height)
c(8, (170, 225, 480, 395), 420, "15LD350_cotes.png"); c(8, (230, 20, 420, 195), 300, "15LD350_photo.png"); c(8, (20, 230, 170, 390), 300, "15LD350_photo_face.png")
c(4, (0, 0, 497, 702), 130, "15LD_texte_dessus.png"); c(5, (0, 0, 497, 702), 200, "15LD_gros_plan_dessus.png"); c(1, (100, 230, 420, 620), 260, "15LD_face_avant.png"); c(13, (0, 0, 497, 702), 170, "brides.png"); c(12, (0, 0, 497, 260), 200, "application.png")
