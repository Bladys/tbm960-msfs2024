import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB"); print(im.size); m = int(sys.argv[3])
r = min(1.0, m/max(im.size)); im.resize((int(im.width*r), int(im.height*r)), Image.LANCZOS).save(sys.argv[2])
