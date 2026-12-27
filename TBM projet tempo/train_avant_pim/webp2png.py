import sys
from PIL import Image
im = Image.open(sys.argv[1]); print(im.size, im.mode, im.format); im.convert("RGBA").save(sys.argv[2])
