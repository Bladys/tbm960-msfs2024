import sys
from PIL import Image, ExifTags
keep={'Make','Model','LensModel','FocalLength','FocalLengthIn35mmFilm','DateTimeOriginal','ExifImageWidth','ExifImageHeight','FNumber','ExposureTime','ISOSpeedRatings','FocalPlaneXResolution','FocalPlaneResolutionUnit','SubjectDistance','Software','LensSpecification'}
for f in sys.argv[1:]:
    im=Image.open(f)
    ex=im.getexif()
    d={}
    for k,v in ex.items():
        n=ExifTags.TAGS.get(k,k)
        if n in keep: d[n]=v
    try:
        for k,v in ex.get_ifd(0x8769).items():
            n=ExifTags.TAGS.get(k,k)
            if n in keep: d[n]=v
    except Exception as e: d['err']=str(e)
    print(f.split('/')[-1],im.size)
    for k,v in d.items(): print('    ',k,':',v)
