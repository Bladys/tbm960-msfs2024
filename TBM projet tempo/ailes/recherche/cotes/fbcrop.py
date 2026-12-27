from PIL import Image, ImageDraw
import numpy as np
D="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"; O="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
im=Image.open(D+'TBM940_D-FBNV_2025-09-24_dessous_train_sorti_4032.jpg').convert('RGB')
def cr(box,s,out,pas=20,g=.55,pc=96):
    x0,y0,x1,y1=box; a=np.asarray(im.crop(box),float); lo,hi=np.percentile(a,1),np.percentile(a,pc); c=Image.fromarray((np.clip((a-lo)/(hi-lo),0,1)**g*255).astype('uint8')).resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS); d=ImageDraw.Draw(c)
    for x in range((x0//pas+1)*pas,x1,pas): d.line([((x-x0+.5)*s,0),((x-x0+.5)*s,c.height)],fill=(0,150,150) if x%100 else (255,0,255)); d.text(((x-x0+.5)*s+1,1),str(x),fill=(255,0,0))
    for y in range((y0//pas+1)*pas,y1,pas): d.line([(0,(y-y0+.5)*s),(c.width,(y-y0+.5)*s)],fill=(0,150,150) if y%100 else (255,0,255)); d.text((1,(y-y0+.5)*s+1),str(y),fill=(255,0,0))
    c.save(O+out,quality=91); print(out,c.size)
if __name__=='__main__':
    cr((2060,700,2500,1180),3.3,'v_fb_4.jpg'); cr((2060,1140,2560,1640),3.3,'v_fb_5.jpg')
