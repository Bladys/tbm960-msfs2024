# planche.py <nom> <zoom> p1 p2 ... : pages du manuel cote a cote -> img/<nom>.png
import warnings; warnings.filterwarnings("ignore")
import fitz, sys, io
from PIL import Image
P=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf"
O=r"H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/systemes/img/"
d=fitz.open(P); z=float(sys.argv[2]); ims=[]
for n in map(int,sys.argv[3:]):
    pm=d[n-1].get_pixmap(matrix=fitz.Matrix(z,z)); ims.append(Image.open(io.BytesIO(pm.tobytes("png"))).convert("RGB"))
w=sum(i.width for i in ims); h=max(i.height for i in ims)
im=Image.new("RGB",(w,h),"white"); x=0
for i in ims: im.paste(i,(x,0)); x+=i.width
im.save(O+sys.argv[1]+".png"); print(sys.argv[1],im.size)
