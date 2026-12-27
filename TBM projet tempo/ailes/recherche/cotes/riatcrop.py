from PIL import Image, ImageDraw
P="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/empennage/photos/riat19_orig.jpg"
OUT="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
im=Image.open(P).convert('RGB')
def crop(x0,y0,x1,y1,s,out,pas=50,rot=0):
    c=im.crop((x0,y0,x1,y1)); c=c.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS)
    import numpy as np
    a=np.asarray(c,float); lo,hi=np.percentile(a,1),np.percentile(a,99); a=np.clip((a-lo)/(hi-lo),0,1)**.75*255; c=Image.fromarray(a.astype('uint8')); d=ImageDraw.Draw(c)
    for x in range((x0//pas+1)*pas,x1,pas):
        d.line([((x-x0+.5)*s,0),((x-x0+.5)*s,c.height)],fill=(255,0,255) if x%(5*pas)==0 else (0,150,150),width=1); d.text(((x-x0+.5)*s+2,2),str(x),fill=(255,255,0))
    for y in range((y0//pas+1)*pas,y1,pas):
        d.line([(0,(y-y0+.5)*s),(c.width,(y-y0+.5)*s)],fill=(255,0,255) if y%(5*pas)==0 else (0,150,150),width=1); d.text((2,(y-y0+.5)*s+1),str(y),fill=(255,255,0))
    c.save(OUT+out,quality=92); print(out,c.size)
if __name__=='__main__':
    crop(1800,1380,2620,2060,2.2,'v_riat_G1.jpg'); crop(1950,1900,2900,2500,1.9,'v_riat_G2.jpg'); crop(2300,2350,3250,2850,1.9,'v_riat_G3.jpg'); crop(2550,2900,3850,3680,1.4,'v_riat_D.jpg')
