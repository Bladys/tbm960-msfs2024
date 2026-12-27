import os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
R="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
for d in ("volets_photos/avions","volets_photos/bas_N101NX","volets_documents"):
    for f in sorted(os.listdir(R+d)):
        try: im=Image.open(R+d+"/"+f); print(d.split("/")[-1], f, im.size)
        except Exception as e: pass
