# photo Daher b : deroule la cuvette de la jante cote fuselage pour lire ses aretes circulaires (rayon, profondeur)
import sys,io,contextlib; sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ')
with contextlib.redirect_stdout(io.StringIO()): from photob import *
from PIL import Image, ImageOps, ImageDraw
from scipy.ndimage import map_coordinates, gaussian_filter
S='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ/'
im=np.asarray(Image.open(S+'ref/b_jante.png').convert('L'),float)
PR=[(5.05,-.10),(4.88,.04),(4.84,0),(4.74,0),(4.63,.055),(4.02,.39),(3.89,.48),(3.83,.72),(3.77,.76),(3.585,1.57),(3.562,1.77),(3.0,1.77)]
r=np.array([p[0] for p in PR]); d=np.array([p[1] for p in PR]); s=np.r_[0,np.cumsum(np.hypot(np.diff(r),np.diff(d)))]; q=np.arange(0,s[-1],.01); R=np.interp(q,s,r); D=np.interp(q,s,d)
A=np.arange(60,330,1.0); G=np.zeros((len(q),len(A))); 
def pix(rr,dd,a): p=mb.proj(C,(L+dd,rr*np.cos(np.radians(a)),rr*np.sin(np.radians(a)))); return (p[0]-747)*685/116,(p[1]-643)*1400/237
for j,a in enumerate(A):
    P=np.array([pix(x,y,a) for x,y in zip(R,D)]); G[:,j]=map_coordinates(im,[P[:,1],P[:,0]],order=1,mode='nearest')
np.save(S+'mes/cuvette.npy',G); g=gaussian_filter(G,(2,3)); o=Image.fromarray(np.uint8(np.clip(g,0,255))); o=ImageOps.autocontrast(o,cutoff=1).resize((len(A)*5,len(q)*3)); dr=ImageDraw.Draw(o)
for x,n in zip(s,range(len(s))): dr.line([(0,x*300),(12,x*300)],fill=255); dr.text((15,x*300-6),'%.2f/%.2f'%PR[n],fill=255)
for a in range(60,330,30): dr.line([((a-60)*5,0),((a-60)*5,20)],fill=255); dr.text(((a-60)*5+3,2),str(a),fill=255)
o.save(S+'vues/cuvette.png'); print(o.size)
if __name__=='__main__':
    for a in (120,140,160,180,200,220,240,260):
        c=g[:,int(a-60)]; m=[i for i in range(4,len(c)-4) if c[i]==c[i-4:i+5].min()]; M=[i for i in range(4,len(c)-4) if c[i]==c[i-4:i+5].max()]
        print(a,'creux',[('%.2f/%.2f'%(R[i],D[i]),int(c[i])) for i in m],'| cretes',[('%.2f/%.2f'%(R[i],D[i]),int(c[i])) for i in M])
