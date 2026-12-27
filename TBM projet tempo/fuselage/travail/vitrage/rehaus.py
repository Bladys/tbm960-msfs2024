"""agrandissement a contraste local renforce : rehaus.py vue x0,y0,x1,y1 sortie [rayon] ; les vis du modele en cercles sur la moitie droite"""
import sys; ARG=sys.argv[1:]; SOR=ARG[3]
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/vitrage/vlig3.py",encoding="utf8").read().split("cr=im.crop")[0])
from PIL import ImageFilter
b=[int(t) for t in b]; k=1500/(b[2]-b[0]); g=np.asarray(im.convert("L").crop(b),float); g=np.asarray(Image.fromarray(g.astype(np.uint8)).resize((1500,int((b[3]-b[1])*k)),Image.BICUBIC),float)
fl=np.asarray(Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.GaussianBlur(9*k)),float); e=g-fl; e=e/ (2.5*np.percentile(np.abs(e),80)+1e-6); r=Image.fromarray(np.clip(128+110*np.tanh(e),0,255).astype(np.uint8)).convert("RGB"); o=r.copy(); d=ImageDraw.Draw(o)
f=lambda X:((proj(c,X)-[q["x0"],q["y0"]])*Z-[b[0]-dx,b[1]-dy])*k; vu=lambda X:((X-np.array(c["pos"]))*K0.normale(K0.de_points(X))).sum(1)<0
for x,m in zip(f(VI),vu(VI)):
    if m: d.ellipse((x[0]-9,x[1]-9,x[0]+9,x[1]+9),outline=(255,60,0),width=2)
for i in range(int(b[0]//20+1)*20,b[2],20): d.text(((i-b[0])*k+2,4),str(i),fill=(255,255,0))
for i in range(int(b[1]//20+1)*20,b[3],20): d.text((4,(i-b[1])*k-5),str(i),fill=(255,255,0))
w=Image.new("RGB",(3006,r.height)); w.paste(r,(0,0)); w.paste(o,(1506,0)); w.save(V+"vues/"+SOR); print(w.size,"echelle",k)
