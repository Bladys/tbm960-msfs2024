import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[Image.open(f).convert("RGB") for f in sys.argv[4:]]; L=[a.resize((w,round(a.height*w/a.width)),Image.LANCZOS) for a in L]; h=max(a.height for a in L)
W=Image.new("RGB",(cols*w,-(-len(L)//cols)*h))
for i,a in enumerate(L): W.paste(a,(i%cols*w,i//cols*h))
W.save(out,quality=92)
