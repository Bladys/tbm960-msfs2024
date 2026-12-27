import sys,os,glob
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
d=sys.argv[1]
for p in sorted(glob.glob(os.path.join(d,"webfetch-*"))):
    if os.path.splitext(p)[1].lower() not in (".jpg",".jpeg",".png",".webp"): continue
    try:
        im=Image.open(p); ex=im.getexif()
        sub=ex.get_ifd(0x8769) if ex else {}
        m=ex.get(272,"") ; dt=sub.get(36867,""); fl=sub.get(37386,"")
        print(os.path.basename(p)[9:-4], im.size, os.path.getsize(p)//1024,"KB", m, dt, fl)
    except Exception as e: print(os.path.basename(p), "ERR", e)
