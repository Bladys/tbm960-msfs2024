import sys; from PIL import Image
I=[Image.open(f).convert("RGB") for f in sys.argv[2:]]; W=Image.new("RGB",(sum(i.size[0]+6 for i in I),max(i.size[1] for i in I))); x=0
for i in I: W.paste(i,(x,0)); x+=i.size[0]+6
W.save(sys.argv[1],quality=92)
