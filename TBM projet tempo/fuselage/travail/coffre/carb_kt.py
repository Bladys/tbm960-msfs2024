from trace import *
from PIL import ImageEnhance
vis = np.array([(17.2,-23.3,-79.9),(17.7,-23.1,-81.8),(17.6,-23.2,-83.8),(17.5,-23.2,-85.9),(17.5,-23.3,-87.9),(16.9,-23.7,-89.8)]); cont = np.array([(14.4,-24.3,-78.7),(16.5,-23.7,-78.8),(17.5,-23.2,-79.7),(18.0,-22.9,-80.9),(17.9,-23.0,-88.1),(17.7,-23.2,-89.3),(17.3,-23.5,-90.2),(16.6,-24.0,-90.6),(15.1,-24.6,-90.7),(13.1,-25.1,-90.6)]); pap = np.array([(15.0,-24.5,-87.9),(12.9,-25.0,-88.9)])
for v, box in (("kt_av", (200, 780, 620, 930)), ("hf_av", (150, 720, 520, 930)), ("ho_soute", (150, 760, 650, 935))):
    print(v, np.round(projette(v, vis), 0).tolist()); x0, y0, x1, y1 = box; k = 3
    im = Image.open(W_ + "vues_fus/" + v + ".jpg").convert("RGB").crop(box); im = im.resize((im.width * k, im.height * k), Image.LANCZOS); im = ImageEnhance.Brightness(im).enhance(2.0); d = ImageDraw.Draw(im); q = lambda P: [tuple((r - [x0, y0]) * k) for r in projette(v, P)]
    for c in q(vis): d.ellipse([c[0] - 6, c[1] - 6, c[0] + 6, c[1] + 6], outline=(0, 255, 255))
    d.line(q(cont), fill=(0, 255, 0)); d.line(q(pap), fill=(255, 0, 255)); im.save("cal/carb_%s.jpg" % v, quality=90)
