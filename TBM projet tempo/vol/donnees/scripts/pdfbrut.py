# pdfbrut.py fichier.pdf : texte simple d'un article (ordre de lecture du PDF)
import sys, warnings
warnings.filterwarnings('ignore')
import pymupdf
d=pymupdf.open(sys.argv[1]); print('pages',len(d),d.metadata.get('title'))
for i,p in enumerate(d,1):
    t=p.get_text('text'); print(f'=== page {i} === {len(t)} car., {len(p.get_images())} images'); print(t)
