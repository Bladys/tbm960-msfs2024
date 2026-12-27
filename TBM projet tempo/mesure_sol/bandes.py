# -*- coding: utf-8 -*-
"""bandes.py capture rendu x0 y0 x1 y1 k sortie [gamma] : la meme zone, capture en haut, rendu en bas"""
import sys
from PIL import Image
import numpy as np
a,b,x0,y0,x1,y1,k,s=sys.argv[1:9]; x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); k=float(k); g=float(sys.argv[9]) if len(sys.argv)>9 else 1.6
f=lambda n,g:Image.fromarray((255*(np.asarray(Image.open(n).convert('RGB').crop((x0,y0,x1,y1)).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS))/255.)**(1/g)).astype(np.uint8))
A,B=f(a,g),f(b,g*1.2); C=Image.new('RGB',(A.width,A.height*2+6),(255,0,255)); C.paste(A,(0,0)); C.paste(B,(0,A.height+6)); C.save(s); print(C.size)
