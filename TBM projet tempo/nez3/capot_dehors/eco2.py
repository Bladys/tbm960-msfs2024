from commun import *
from PIL import ImageOps, ImageFilter
def loc(ph,box,larg,nom,s=60,k=2.2):
    im=crop(ph,box,larg); a=np.asarray(im,float).mean(2); from scipy.ndimage import gaussian_filter as G; b=G(a,s); q=np.clip(128+(a-b)*k*2,0,255).astype(np.uint8); o=Image.new("RGB",(im.width,im.height*2)); o.paste(im,(0,0)); o.paste(Image.merge("RGB",[Image.fromarray(q)]*3),(0,im.height)); d=ImageDraw.Draw(o); z=larg/box[2]
    for u in range(0,im.width,100):
        d.line([(u,im.height),(u,im.height+12)],fill=(255,255,0)); d.text((u+2,im.height),str(u),fill=(255,255,0))
    for v in range(0,im.height,50): d.line([(0,im.height+v),(10,im.height+v)],fill=(255,255,0)); d.text((12,im.height+v-5),str(v),fill=(255,255,0))
    o.save(MOI+"/vues/"+nom,quality=90); print(nom,o.size,z)
loc("wab3",(3960,2340,800,440),1800,"eco2_wab3.jpg"); loc("n330kt",(1094,2300,560,240),1800,"eco2_kt.jpg",k=3); loc("n961pg",(4850,2070,320,170),1800,"eco2_pg.jpg",k=3)
