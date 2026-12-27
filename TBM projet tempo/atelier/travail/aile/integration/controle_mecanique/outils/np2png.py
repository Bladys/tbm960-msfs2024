import sys, glob, os, numpy as np
from PIL import Image
for f in glob.glob(os.path.join(sys.argv[1], "*.npy")): Image.fromarray(np.load(f)).save(f[:-4] + ".png"); os.remove(f)
