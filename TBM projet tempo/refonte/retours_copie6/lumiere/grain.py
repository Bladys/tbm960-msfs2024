# grain.py <ao.png>... : grain d'une carte d'occlusion = ecart type du bruit pixel a pixel (0..255) dans les zones ou l'ombre varie doucement ; ombres moyennes (60..230), la ou il se voit
import sys, numpy as np
from PIL import Image; from scipy import ndimage as N; Image.MAX_IMAGE_PIXELS=None
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert("RGB"))[...,0].astype(np.float32); c=N.binary_erosion(a<252,iterations=6); g=N.gaussian_filter(a,4); gr=N.gaussian_gradient_magnitude(a,4); m=c&(g>60)&(g<230)&(gr<1.0); h=(a-N.uniform_filter(a,3))*np.sqrt(9/8); s=np.maximum(N.uniform_filter(h*h,33),0)**.5; print("%-60s %d px : grain median %.2f, 95 %% %.2f sur 255 (%.1f %% des pixels juges)"%(f[-60:],a.shape[0],np.median(s[m]),np.quantile(s[m],.95),100*m.mean()))
