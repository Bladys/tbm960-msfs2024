import sys
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
def planche(L, nom, col=4, w=380, h=290):
    r = (len(L) + col - 1) // col; W = Image.new("RGB", (col * w, r * h), (40, 40, 40)); d = ImageDraw.Draw(W)
    for i, f in enumerate(L):
        im = Image.open(f).convert("RGB"); s = im.size; im.thumbnail((w - 6, h - 18)); W.paste(im, ((i % col) * w + 3, (i // col) * h + 15)); d.text(((i % col) * w + 4, (i // col) * h + 2), f.replace("\\", "/").split("/")[-1] + "  %dx%d" % s, fill=(255, 255, 0))
    W.save(nom, quality=88); print(nom, W.size)
if __name__ == "__main__":
    import glob; planche(sorted(sum([glob.glob(a) for a in sys.argv[2:]], [])), sys.argv[1])
