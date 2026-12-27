# k121.py : coupe du nez de la profondeur braquee, des levres, du longeron et des bras de charniere, a un x donne -> ref/q5.jpg
import numpy as np, sys
from PIL import Image, ImageDraw
from sansblender import E
BR={44.5:((4.52,-1.25),(4.52,2.24),(2.9,2.06),(.15,.44)),89.225:((3.62,-1.0),(3.62,1.93),(2.3,1.78),(1.85,1.25),(.12,.38))}
S=75; o=Image.new("RGB",(8*S*3,6*S*2),(255,255,255)); d=ImageDraw.Draw(o)
for r,x in enumerate((44.5,89.225)):
    a0=float(E.axe_prof(x)); m=float(E.milieu_plan(x,a0)); N=E.arc_nez(np.array([x]))[0]; n=np.stack([N[:,2]-a0,N[:,1]-m],1)
    for c,de in enumerate((-10,0,30)):
        P=lambda q:[(c*8*S+(6-u)*S,r*6*S+(3-v)*S) for u,v in q]; g=np.radians(-de); q=np.stack([n[:,0]*np.cos(g)-n[:,1]*np.sin(g),n[:,0]*np.sin(g)+n[:,1]*np.cos(g)],1)
        for k in range(-2,7): d.line(P([(k,-3),(k,3)]),fill=(225,225,225))
        for k in range(-3,4): d.line(P([(-2,k),(6,k)]),fill=(225,225,225))
        d.line(P(q),fill=(0,0,255),width=2); lh,lb,lo=(float(k(x)) for k in (E.levre_haut,E.levre_bas,E.longeron))
        for l,s in ((lh,1),(lb,-1)):
            aa=np.linspace(l,l+7,30); y=np.array([float(E.y_plan(x,t,s)) for t in aa])-m
            for e in (0,.06): d.line(P(list(zip(aa-a0,y-e*s))),fill=(0,0,0))
        d.line(P([(lo-a0,-2),(lo-a0,2)]),fill=(0,150,0),width=2); d.line(P([(u,-v) for u,v in BR[x]]),fill=(255,0,0),width=2); d.text((c*8*S+10,r*6*S+8),"x %.1f prof %+d y %.2f"%(x,de,m),fill=(0,0,0))
        for i in (1,8,12): u,v=P([q[i]])[0]; d.ellipse((u-4,v-4,u+4,v+4),outline=(0,0,255))
        if x>80: u,v=P([(-377.6-a0,28.6-m)])[0]; d.line([(u-7,v),(u+7,v)],fill=(255,0,255),width=3)
o.save("ref/q5.jpg",quality=92)
