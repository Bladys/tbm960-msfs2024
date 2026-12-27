import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
O="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
A=Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/pointage/photos/n961pg.jpg").convert('RGB')
def cr(x0,y0,x1,y1,s,out,sg=20,pas=20):
    a=np.asarray(A.crop((x0-60,y0-60,x1+60,y1+60)),float).mean(-1); b=(a-gaussian_filter(a,sg))[60:-60,60:-60]; lo,hi=np.percentile(b,3),np.percentile(b,97); q=(np.clip((b-lo)/(hi-lo),0,1)*255).astype('uint8'); c=Image.fromarray(q).resize(((x1-x0)*s,(y1-y0)*s),Image.BICUBIC).convert('RGB'); d=ImageDraw.Draw(c)
    for x in range((x0//pas+1)*pas,x1,pas): d.line([((x-x0+.5)*s,0),((x-x0+.5)*s,c.height)],fill=(0,110,110) if x%100 else (255,0,255)); d.text(((x-x0+.5)*s+1,1),str(x),fill=(255,255,0))
    for y in range((y0//pas+1)*pas,y1,pas): d.line([(0,(y-y0+.5)*s),(c.width,(y-y0+.5)*s)],fill=(0,110,110) if y%100 else (255,0,255)); d.text((1,(y-y0+.5)*s+1),str(y),fill=(255,255,0))
    c.save(O+out,quality=90); print(out,c.size)
if __name__=='__main__':
    cr(1360,2170,1880,2330,3,'v_pg_d1.jpg'); cr(1840,2190,2360,2350,3,'v_pg_d2.jpg'); cr(2280,2220,2720,2380,3,'v_pg_d3.jpg')
