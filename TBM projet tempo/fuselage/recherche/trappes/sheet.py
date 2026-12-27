# usage: sheet.py out.jpg cellw cellh cols file1 label1 file2 label2 ...
import sys
from PIL import Image, ImageDraw
out,cw,ch,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
a=sys.argv[5:]; it=[(a[i],a[i+1]) for i in range(0,len(a),2)]
rows=(len(it)+cols-1)//cols
s=Image.new("RGB",(cw*cols,(ch+16)*rows),"white"); d=ImageDraw.Draw(s)
for i,(f,l) in enumerate(it):
    im=Image.open(f).convert("RGB"); sz=im.size
    im.thumbnail((cw-6,ch-4)); x=(i%cols)*cw; y=(i//cols)*(ch+16)
    s.paste(im,(x,y+16)); d.text((x+2,y+2),f"{l} {sz}",fill="black")
s.save(out,quality=88); print(s.size)
