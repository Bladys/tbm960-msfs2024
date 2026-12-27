# k126c.py : cameras communes (photos_fus.json) des 960 vus de l'avant, avec distorsion
import json, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
C=json.load(open("../../src/photos_fus.json"))["cameras"]; PH=dict(fhahf554="ebace23_554_960.jpg",n330kt="N330KT_960.jpg",n961pg="N961PG_960.jpg",n960dh="N960DH_960.jpg",fhahf651="ebace23_651_960.jpg")
def cam2(n):
    c=C[n]; R=np.array(c["R"]); pos=np.array(c["pos"]); f=c["f"]; k=c.get("k1",0); w,h=c["w"],c["h"]
    def px(P):
        X=(np.atleast_2d(np.asarray(P,float))-pos)@R.T; u=X[:,:2]/X[:,2:]; r2=(u**2).sum(1,keepdims=True); return np.array([w/2,h/2])+f*u*(1+k*r2)
    return px
