import sys, pymupdf, io
from PIL import Image
d = pymupdf.open(sys.argv[1]); out = sys.argv[2]
for pn in range(len(d)):
    for k, im in enumerate(d[pn].get_images(full=True)):
        b = d.extract_image(im[0]); img = Image.open(io.BytesIO(b["image"])); print(pn+1, k, im[0], img.size, img.mode, b["ext"])
        img = img.convert("RGB"); img.save(f"{out}/img_p{pn+1}_{k}.png")
