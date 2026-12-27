# $PY vite.py sortie.jpg vue... : planche contact des rendus bruts
import sys; from PIL import Image
L=[Image.open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/i_%s.png"%k).convert("RGB") for k in sys.argv[2:]]; h=700; L=[i.resize((int(i.size[0]*h/i.size[1]),h)) for i in L]; A=Image.new("RGB",(sum(i.size[0]+6 for i in L),h)); x=0
for i in L: A.paste(i,(x,0)); x+=i.size[0]+6
A.save(sys.argv[1],quality=88)
