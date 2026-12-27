from atelier import *
def quadrille(vue, b, z, sortie, pas=50, clair=.8, pieces=None, double=False):
    im = Image.open(VD + "v%s.png" % vue).convert("RGB").crop(b); im = im.resize((int(im.width * z), int(im.height * z)), Image.LANCZOS).point(lambda v: int(255 * (v / 255) ** clair))
    if pieces:
        _, mo, m = dessine(pieces, vue, b, z); a = np.asarray(im).copy(); m = m[:a.shape[0], :a.shape[1]]; a[m] = (0, 255, 60); im = Image.fromarray(a)
        if double: d_ = Image.new('RGB', (im.width, im.height * 2 + 4)); d_.paste(mo, (0, im.height + 4)); suite = d_
    d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 13)
    for x in range(int(math.ceil(b[0] / pas) * pas), b[2], pas): u = (x - b[0]) * z; d.line((u, 0, u, im.height), fill=(0, 220, 255) if x % 100 == 0 else (0, 110, 140)); d.text((u + 2, 1), str(x), fill=(255, 255, 0), font=f)
    for y in range(int(math.ceil(b[1] / pas) * pas), b[3], pas): u = (y - b[1]) * z; d.line((0, u, im.width, u), fill=(255, 0, 255) if y % 100 == 0 else (140, 0, 140)); d.text((2, u + 1), str(y), fill=(255, 255, 0), font=f)
    if pieces and double: suite.paste(im, (0, 0)); im = suite
    im.save(sortie, quality=93); print(sortie[-20:], im.size)
if __name__ == "__main__":
    quadrille("906", (150, 520, 700, 960), 2.7, REF + "k906.jpg"); quadrille("874", (130, 560, 560, 900), 3.4, REF + "k874.jpg"); quadrille("877", (60, 640, 560, 1050), 3.0, REF + "k877.jpg")
