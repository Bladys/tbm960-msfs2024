import sys,glob,os,numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edges import *
g=gray(load(glob.glob(sys.argv[1]+'/webfetch-*-ay7sto.png')[0]))
S=5.2524; cx=503.12; cy=927.49
# vertical panel lines on lower fuselage between x=440..720 : local minima of column mean
def vlines(y0,y1,x0,x1,name):
    p=g[y0:y1,x0:x1].mean(0)
    from numpy import convolve,ones
    base=np.convolve(np.pad(p,6,mode='edge'),np.ones(13)/13,'valid')
    d=p-base
    idx=[i for i in range(1,len(d)-1) if d[i]<d[i-1] and d[i]<=d[i+1] and d[i]<-4]
    print(name,[(x0+i,round(float(d[i]),1),round((x0+i-cx)*S)) for i in idx])
vlines(745,790,440,720,'fuselage 745-790')
vlines(700,740,440,720,'fuselage 700-740')
vlines(812,836,495,712,'door 812-836')
# door edges
for y in (815,820,825,830,835):
    r=np.where(g[y,470:740]<215)[0]+470
    print('door row',y,r.min(),r.max())
# door lower edge slope
pts=[]
for x in range(545,700,5):
    v=g[820:860,x]; i=np.where(v<215)[0].max(); a,b=v[i],v[i+1]; pts.append((x,820+i+(215-a)/(b-a)))
pts=np.array(pts); k=np.polyfit(pts[:,0],pts[:,1],1); print('door lower edge slope deg',np.degrees(np.arctan(k[0])),'res',np.abs(np.polyval(k,pts[:,0])-pts[:,1]).max())
# belly line aft of door
pts=[]
for x in range(720,900,5):
    v=g[790:850,x]; i=np.where(v<215)[0].max(); a,b=v[i],v[i+1]; pts.append((x,790+i+(215-a)/(b-a)))
pts=np.array(pts); k=np.polyfit(pts[:,0],pts[:,1],1); print('belly slope deg aft of door',np.degrees(np.arctan(k[0])),pts[0],pts[-1])
# main tyre right edge circle (near wheel)
pts=[]
for y in range(925,975):
    row=g[y,1060:1115]; i=np.where(row<130)[0]
    if len(i):
        i=i.max(); a,b=row[i],row[i+1]; pts.append((1060+i+(130-a)/(b-a),y))
print('near main tyre right edge',pts[::8])
