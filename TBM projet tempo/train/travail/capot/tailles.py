import sys, os
from PIL import Image
for d in sys.argv[1:]:
    for f in sorted(os.listdir(d)):
        if f.lower().endswith((".jpg",".png",".webp",".jpeg")):
            try:
                im=Image.open(os.path.join(d,f)); print(d.split("/")[-1], f, im.size)
            except Exception as e: print(f, e)
