import sys,os
from PIL import Image, ExifTags
Image.MAX_IMAGE_PIXELS=None
for f in sys.argv[1:]:
    try:
        im=Image.open(f); e=im.getexif(); d={ExifTags.TAGS.get(k,k):v for k,v in e.items()}
        try:
            s=e.get_ifd(0x8769); d.update({ExifTags.TAGS.get(k,k):v for k,v in s.items()})
        except Exception: pass
        keep={k:d.get(k) for k in ('Make','Model','LensModel','FocalLength','FocalLengthIn35mmFilm','DateTimeOriginal','Artist','ImageDescription') if d.get(k)}
        print(os.path.basename(f),im.format,im.size,os.path.getsize(f)//1024,'KB',keep)
    except Exception as ex: print(f,'ERR',ex)
