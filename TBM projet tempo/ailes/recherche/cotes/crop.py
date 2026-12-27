import sys
from PIL import Image
f,x0,y0,x1,y1,s,o=sys.argv[1:8]
im=Image.open(f).convert('L' if len(sys.argv)>8 and sys.argv[8]=='inv' else 'RGB')
c=im.crop((int(x0),int(y0),int(x1),int(y1)))
s=float(s)
c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS if s<4 else Image.NEAREST)
if len(sys.argv)>8 and sys.argv[8]=='inv':
    from PIL import ImageOps
    c=ImageOps.invert(c)
c.save(o)
print(c.size)
