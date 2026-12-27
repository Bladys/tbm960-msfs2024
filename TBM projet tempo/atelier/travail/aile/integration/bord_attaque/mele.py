# mêle une photo et un rendu : mele.py <photo> <rendu> <sortie> x0 y0 w h ; donne photo, rendu, fondu et contours du rendu sur la photo (silhouette en jaune si le rendu a un canal alpha)
import sys
from PIL import Image, ImageFilter, ImageChops, ImageOps
Image.MAX_IMAGE_PIXELS = None
p, r, s = sys.argv[1:4]; x0, y0, w, h = map(float, sys.argv[4:8]); R0 = Image.open(r); al = R0.getchannel("A") if R0.mode == "RGBA" else None; R = R0.convert("RGB"); P = Image.open(p).convert("RGB").crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize(R.size, Image.LANCZOS)
if al: fond = Image.new("RGB", R.size, (120, 118, 115)); fond.paste(R, mask=al); R = fond
F = Image.blend(P, R, .5); e = ImageOps.grayscale(R).filter(ImageFilter.GaussianBlur(1)).filter(ImageFilter.FIND_EDGES); e = e.point(lambda v: 255 if v > 14 else 0); K = P.copy(); K.paste((255, 0, 60), mask=e)
if al: b = al.point(lambda v: 255 if v > 127 else 0); K.paste((255, 220, 0), mask=ImageChops.difference(b, b.filter(ImageFilter.MinFilter(3))))
W, H = R.size; O = Image.new("RGB", (2 * W, 2 * H)); O.paste(P, (0, 0)); O.paste(R, (W, 0)); O.paste(F, (0, H)); O.paste(K, (W, H)); O.save(s, quality=90); print(O.size)
