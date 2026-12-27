from PIL import Image, ImageDraw
def cote(L, f, h=560, cl=None):
    I = []
    for n, im in L:
        im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS); im = im.point(cl) if cl else im; D = ImageDraw.Draw(im); D.rectangle((0, 0, 8 + 6.2 * len(n), 16), fill=(0, 0, 0)); D.text((4, 3), n, fill=(255, 220, 0)); I.append(im)
    P = Image.new("RGB", (sum(i.width for i in I) + 6 * (len(I) - 1), h), (255, 255, 255)); x = 0
    for i in I: P.paste(i, (x, 0)); x += i.width + 6
    P.save(f); print(f, P.size)
