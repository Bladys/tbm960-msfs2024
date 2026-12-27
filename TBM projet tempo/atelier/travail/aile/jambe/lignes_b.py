import sys; sys.argv=['x']
import numpy as np, cale, avex as AX
from PIL import Image, ImageDraw
from scipy.optimize import least_squares
np.set_printoptions(precision=2,suppress=True)
pj,photo,_=cale.camera('b'); im=Image.open(photo).convert('RGB')
def p(u,h,d): return np.asarray(pj(np.array([[u,d,h]],float))[0]).reshape(-1)[:2]
def cercle(c,R,d): return [tuple(p(c[0]+R*np.cos(t),c[1]+R*np.sin(t),d)) for t in np.linspace(0,2*np.pi,49)]
def vue(b,k,sortie,traces):
    c=im.crop(b).resize((int((b[2]-b[0])*k),int((b[3]-b[1])*k)),Image.LANCZOS); a=np.asarray(c,float); m=a.mean((0,1)); c=Image.fromarray(np.clip((a-m)*1.5+128,0,255).astype(np.uint8)); c0=c.copy(); dr=ImageDraw.Draw(c)
    for L,col in traces: dr.line([((x-b[0])*k,(y-b[1])*k) for x,y in L],fill=col,width=1)
    o=Image.new('RGB',(c.width*2+6,c.height)); o.paste(c0,(0,0)); o.paste(c,(c.width+6,0)); o.save(sortie); print(sortie,o.size)
VT=(2.14,8.569)
vue((880,130,945,215),11,'ref/lb1.png',[(cercle(VT,1.42,.46),(255,0,0)),(cercle(VT,1.42,-.6),(0,160,255)),(cercle(VT,1.42,-2.95),(0,200,0)),(cercle(VT,.66,.46),(255,120,0)),(cercle(VT,.66,-.6),(0,80,255))])
def ligne(R,f): return [tuple(p(R*np.cos(np.radians(a)),f(R*np.sin(np.radians(a))),R*np.sin(np.radians(a)))) for a in np.linspace(178,85,40)]
vue((795,115,905,330),5.2,'ref/lb2.png',[(ligne(2.30,lambda d:10.55),(255,0,0)),(ligne(2.30,lambda d:10.55+.22*d),(0,160,255)),(ligne(2.30,lambda d:7.70+.27*d),(255,0,0)),(ligne(2.14,lambda d:4.35),(255,0,0))])
vue((795,320,935,460),6.5,'ref/lb3.png',[(ligne(2.24,lambda d:1.50),(255,0,0)),(ligne(2.14,lambda d:1.74),(255,120,0)),(ligne(2.24,lambda d:.12),(0,160,255))])
# bout avant du bossage sur la photo AVEX
q=np.load('avex_cam.npy'); P,C,v=AX.cam(q)
for d0 in (.46,0,-.4,-.6,-.8,-1.0,-1.2): t=np.linspace(0,2*np.pi,181); z=P(np.stack([VT[0]+1.42*np.cos(t),VT[1]+1.42*np.sin(t),0*t+d0],1)); i=z[:,0].argmin(); print('bossage bout avant d=%.2f : plus a gauche'%d0,z[i])
