# rotated + scaled crops of the two calibrated side photographs, grid in official arm (m) and depth below the straight cabin roof line (m)
import sys, math
from PIL import Image, ImageDraw
B='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/antennes/img/'
P={'G':dict(f='flickr/55021396231.jpg',s=0.011327,x0=50.5,sg=1,ref=(540.0,251.75),th=math.atan(0.0245)),
   'D':dict(f='flickr/53841003630.jpg',s=0.011767,x0=974.2,sg=-1,ref=(515.0,274.0),th=math.atan(0.0265))}
def to_px(k,arm,dep):
    p=P[k]; rx,ry=p['ref']
    armref=0.54+p['sg']*(rx-p['x0'])*p['s']
    u=(arm-armref)/p['s']; v=dep/p['s']
    c,s=math.cos(p['th']),math.sin(p['th'])
    # along axis pointing aft
    return rx+p['sg']*(u*c - v*s), ry+u*s+v*c
def tile(k,a0,a1,d0,d1,ppm,name,step=0.1):
    p=P[k]; im=Image.open(B+p['f']).convert('RGB')
    W=int((a1-a0)*ppm); H=int((d1-d0)*ppm)
    # affine: output (X,Y) -> input px ; left photo keeps nose left, right photo keeps nose right
    def f(X,Y):
        a=a0+X/ppm if p['sg']>0 else a1-X/ppm
        return to_px(k,a,d0+Y/ppm)
    o=f(0,0); ex=f(1,0); ey=f(0,1)
    co=(ex[0]-o[0],ey[0]-o[0],o[0],ex[1]-o[1],ey[1]-o[1],o[1])
    q=im.transform((W,H),Image.AFFINE,co,resample=Image.BICUBIC)
    dr=ImageDraw.Draw(q)
    n=round(a0/step)
    while n*step<=a1+1e-9:
        a=n*step
        if a>=a0:
            X=(a-a0)*ppm if p['sg']>0 else (a1-a)*ppm
            big=abs(a*2-round(a*2))<1e-6
            dr.line([(X,0),(X,H if big else 10)],fill=(255,0,0),width=1); dr.text((X+2,2),'%.2f'%a if step<0.1 else '%.1f'%a,fill=(255,0,0))
        n+=1
    n=round(d0/step)
    while n*step<=d1+1e-9:
        d=n*step
        if d>=d0:
            Y=(d-d0)*ppm; big=abs(d*2-round(d*2))<1e-6
            dr.line([(0,Y),(W if big else 10,Y)],fill=(0,0,255),width=1); dr.text((2,Y+1),'%.2f'%d if step<0.1 else '%.1f'%d,fill=(0,0,255))
        n+=1
    q.save(B+name); print(name,q.size)
if __name__=='__main__':
    a=sys.argv; tile(a[1],*[float(v) for v in a[2].split(',')],float(a[3]),a[4],float(a[5]) if len(a)>5 else 0.1)
