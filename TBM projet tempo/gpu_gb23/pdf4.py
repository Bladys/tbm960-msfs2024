import sys, warnings; warnings.filterwarnings("ignore")
import pymupdf as fitz
d = fitz.open(sys.argv[1]); W = []
for i, p in enumerate(d):
    x = p.get_pixmap(dpi=60); W.append(x); print(i + 1, p.rect, len(p.get_text()), x.width, x.height)
w = max(x.width for x in W); h = max(x.height for x in W); n = len(W); c = 6; r = -(-n // c); from PIL import Image
P = Image.new("RGB", (w * c, h * r), "white")
for i, x in enumerate(W): P.paste(Image.frombytes("RGB", (x.width, x.height), x.samples), ((i % c) * w, (i // c) * h))
P.save(sys.argv[2] + "/planche.png"); print(P.size)
