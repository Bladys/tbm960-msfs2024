# redresse le détail EBACE dans les pixels de la caméra (similitude de local_eb) : écrit ref/eb554_recale.png, fenêtre caméra x0 y0 w h, k px par px
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()):
    from local_eb import *
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
x0, y0, w, h, k = 1290, 1110, 640, 270, 4
I = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg").convert("RGB")
# inverse : photo = (cam - b) / a
ia = 1 / a; ib = -b / a
M = lambda X, Y: ia * complex(X, Y) + ib
# transformation affine PIL : (X, Y) sortie -> (x, y) photo ; sortie = (cam - origine) * k
c0 = M(x0, y0); ex = ia / k; ey = ia * 1j / k
R = I.transform((w * k, h * k), Image.AFFINE, (ex.real, ey.real, c0.real, ex.imag, ey.imag, c0.imag), Image.BICUBIC); R.save("ref/eb554_recale.png")
print("echelle", abs(a), "fenetre caméra", x0, y0, w, h, R.size)
