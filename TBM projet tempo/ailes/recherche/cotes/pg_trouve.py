import numpy as np
from PIL import Image
from scipy.signal import fftconvolve
A=Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/pointage/photos/n961pg.jpg").convert('L'); print('photo',A.size)
B=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/equipements/n961pg_right_wing_under.jpg").convert('L'); print('vignette',B.size)
best=[]
for e in (1.,.5,.6667,.75,.4,.3333,.8,1.25):
    r=4; a=np.asarray(A.resize((A.width//r,A.height//r),Image.LANCZOS),float); w,h=int(B.width*e/r),int(B.height*e/r); b=np.asarray(B.resize((w,h),Image.LANCZOS),float); b=b-b.mean(); b/=np.linalg.norm(b)
    n=fftconvolve(a,b[::-1,::-1],'valid'); s1=fftconvolve(a,np.ones_like(b)/b.size,'valid'); s2=fftconvolve(a*a,np.ones_like(b)/b.size,'valid'); c=n/np.sqrt(np.maximum((s2-s1**2)*b.size,1e-3)); j=np.unravel_index(c.argmax(),c.shape); best.append((c.max(),e,j[1]*r,j[0]*r)); print('echelle %.3f corr %.3f a (%d,%d)'%best[-1][:1] if False else (round(float(c.max()),3),e,j[1]*r,j[0]*r))
