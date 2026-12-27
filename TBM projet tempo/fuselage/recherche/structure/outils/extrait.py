# extrait les images integrees d'une page : extrait.py pdf page prefixe
import sys, warnings
warnings.filterwarnings("ignore")
import fitz
d=fitz.open(sys.argv[1]); p=d[int(sys.argv[2])-1]
for i,im in enumerate(p.get_images(full=True)):
    x=d.extract_image(im[0]); r=p.get_image_rects(im[0]); print(i,im[0],x["width"],x["height"],x["ext"],len(x["image"]),[tuple(round(v,1) for v in q) for q in r])
    open(f"{sys.argv[3]}_{i}.{x['ext']}","wb").write(x["image"])
