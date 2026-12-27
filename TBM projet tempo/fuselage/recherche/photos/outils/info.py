import sys
from PIL import Image, ExifTags
Image.MAX_IMAGE_PIXELS=None
for p in sys.argv[1:]:
    try:
        im = Image.open(p)
        ex = im.getexif()
        d = {ExifTags.TAGS.get(k,k):v for k,v in ex.items()}
        try:
            sub = ex.get_ifd(0x8769); d.update({ExifTags.TAGS.get(k,k):v for k,v in sub.items()})
        except Exception: pass
        keep = {k:str(d[k])[:60] for k in ("Make","Model","DateTimeOriginal","FocalLength","FocalLengthIn35mmFilm","FNumber","ExposureTime","LensModel","Artist","ImageDescription") if k in d}
        print(p.split("/")[-1].split("\\")[-1], im.size, keep)
    except Exception as e:
        print(p, "ERR", e)
