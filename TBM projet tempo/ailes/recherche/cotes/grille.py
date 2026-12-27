from PIL import Image, ImageDraw
import numpy as np
D="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"; O="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"; PH="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/pointage/photos/"
def cr(p,box,s,out=None,pas=100,g=.7,gr=500,pc=98,lignes=True):
    im=Image.open(p).convert('RGB').crop(box); a=np.asarray(im,float); lo,hi=np.percentile(a,1),np.percentile(a,pc); c=Image.fromarray((np.clip((a-lo)/(hi-lo),0,1)**g*255).astype('uint8')).resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); d=ImageDraw.Draw(c); x0,y0,x1,y1=box
    for x in range((x0//pas+1)*pas,x1,pas): d.line([((x-x0+.5)*s,0),((x-x0+.5)*s,c.height if lignes else 12)],fill=(255,0,255) if x%gr==0 else (0,170,170)); d.text(((x-x0+.5)*s+1,1),str(x),fill=(255,0,0))
    for y in range((y0//pas+1)*pas,y1,pas): d.line([(0,(y-y0+.5)*s),(c.width if lignes else 12,(y-y0+.5)*s)],fill=(255,0,255) if y%gr==0 else (0,170,170)); d.text((1,(y-y0+.5)*s+1),str(y),fill=(255,0,0))
    if out: c.save(O+out,quality=90); print(out,c.size)
    return c
def planche(L,out,cols=3):
    im=[cr(*a,**k) for a,k in L]; w=max(i.width for i in im); h=max(i.height for i in im); r=-(-len(im)//cols); S=Image.new('RGB',(w*cols+4*(cols-1),h*r+4*(r-1)),(40,40,40))
    for i,m in enumerate(im): S.paste(m,((i%cols)*(w+4),(i//cols)*(h+4)))
    S.save(O+out,quality=90); print(out,S.size)
