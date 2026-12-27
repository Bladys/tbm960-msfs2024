# zc.py vue X0,Y0,X1,Y1 [facteur] : meme zone (en fraction 0..1000 de la largeur du montage) de la photo et du rendu, cote a cote -> ref/zc.jpg
import sys, json
from PIL import Image
Image.MAX_IMAGE_PIXELS=None; J=json.load(open("cams.json")); SRC={"bl":"../../recherche/empennage/photos/bl7c0508_orig.jpg","nx":"../../recherche/empennage/photos/aero25_833_960.jpg","p2":"../../recherche/empennage/photos/n2pd_4210_3840.jpg","ri":"../../recherche/empennage/photos/riat19_orig.jpg","ds":"../../recherche/empennage/photos/dfbnv_sep_orig.jpg","g45":"../../recherche/empennage/g960/p45_1.png","g06":"../../recherche/empennage/g960/p06_2.png"}
L=[]; W=1000
for s in sys.argv[2:]:
    q=J["vues"][sys.argv[1]]; X0,Y0,X1,Y1=[float(z) for z in s.split(",")]; k=q["w"]/1000; r=Image.open("vues/r_%s.png"%sys.argv[1]).convert("RGB"); e=r.width/1000; h=int(W*(Y1-Y0)/(X1-X0))
    p=Image.open(SRC[q["photo"]]).convert("RGB").transform((W,h),Image.EXTENT,(q["x0"]+X0*k,q["y0"]+Y0*k,q["x0"]+X1*k,q["y0"]+Y1*k),Image.BICUBIC); r=r.transform((W,h),Image.EXTENT,(X0*e,Y0*e,X1*e,Y1*e),Image.BICUBIC); o=Image.new("RGB",(2*W+10,h)); o.paste(p,(0,0)); o.paste(r,(W+10,0)); L.append(o)
o=Image.new("RGB",(2*W+10,sum(a.height+8 for a in L))); y=0
for a in L: o.paste(a,(0,y)); y+=a.height+8
o.save("ref/zc.jpg",quality=92); print(o.size)
