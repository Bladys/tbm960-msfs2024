import glob, os; from PIL import Image; Image.MAX_IMAGE_PIXELS = None
T = "H:/TBM 980/TBM 960/TBM projet tempo/"
for g in sorted(glob.glob(T + "ailes/recherche/photos_videos/TBM9[68]0*")) + sorted(glob.glob(T + "fuselage/recherche/empennage/photos/*")): print(os.path.basename(g), Image.open(g).size)
