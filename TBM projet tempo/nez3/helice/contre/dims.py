import sys, os, glob
from PIL import Image
for p in sys.argv[1:]:
    for f in sorted(glob.glob(p)):
        try:
            im = Image.open(f); print(f, im.size, os.path.getsize(f)//1024, "Ko")
        except Exception as e: print(f, "ERR", e)
