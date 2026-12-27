import sys, numpy as np, haut, cam, noyau, conges
from calque import photo
from PIL import Image, ImageDraw
haut.tout(); n=conges.nap("COQ_PAROI_D","vitre_d"); b=(4240,280,5180,910); im,e=photo("D",b,1200,.6); dr=ImageDraw.Draw(im); U=np.linspace(.4,2.4,200); col=[(0,0,0),(255,0,0),(255,140,0),(230,220,0),(0,170,0),(0,200,220),(0,60,255),(160,0,200)]
for k,v in enumerate((3,4,5,6,7,8,9.5,11)):
    P=n.f(U,np.array([v-1e-6,v]))[:,1]; p=(cam.proj("D",P)-b[:2])*e; dr.line([tuple(x) for x in p],fill=col[k],width=2); dr.text((10,10+14*k),"V=%g"%v,fill=col[k])
im.save("images/coin_D2.png")
