import warnings; warnings.filterwarnings("ignore")
import pymupdf as fitz, os
pdf=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\refs\pim960\pim960.pdf"
out=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche\portes"
d=fitz.open(pdf)
jobs=[
 (657,'A_porte_ensemble',(46,98,160,215),13),
 (657,'A_escalier',(60,195,135,280),18),
 (657,'A_detail12',(108,270,350,525),5.5),
 (660,'B_pilote_exterieur',(46,98,205,240),9),
 (660,'B_pilote_ouverte',(55,262,352,520),5),
 (660,'B_marchepied',(195,425,270,520),16),
 (660,'B_porte_interieur',(90,300,235,480),9),
]
for pg,name,clip,z in jobs:
    p=d[pg-1]
    pix=p.get_pixmap(matrix=fitz.Matrix(z,z),clip=fitz.Rect(*clip),alpha=False)
    f=os.path.join(out,name+'.png'); pix.save(f); print(name,pix.width,pix.height)
