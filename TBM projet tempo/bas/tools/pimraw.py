import sys, warnings
warnings.filterwarnings('ignore')
import pymupdf as fitz
from PIL import Image
import io
d=fitz.open(sys.argv[1]); out=sys.argv[2]
im=d.extract_image(73); print(im['ext'],im['width'],im['height'])
I=Image.open(io.BytesIO(im['image'])).convert('RGB'); I.save(out+'/pim12_raw.png')
W,H=I.size
# nose gear crop
c=I.crop((60,150,320,300)); c=c.resize((c.width*7,c.height*7),Image.LANCZOS); c.save(out+'/pim12_ng.png'); print(c.size)
