import sys, json, numpy as np; from PIL import Image, ImageDraw
F=json.load(open(sys.argv[1])); c=np.array([float(x) for x in sys.argv[2].split(",")]); d=np.array([float(x) for x in sys.argv[3].split(",")]); d/=np.linalg.norm(d); l=float(sys.argv[4]); W=1500; H=950
u=np.cross((0,1.0,0),d); u/=np.linalg.norm(u); v=np.cross(d,u); im=Image.new("RGB",(W,H),"white"); dr=ImageDraw.Draw(im); e=W/l; q=lambda P: [(W/2+float((p-c)@u)*e, H/2-float((p-c)@v)*e) for p in np.array(P)]
F.sort(key=lambda f: float((np.array(f["P"]).mean(0)-c)@d)); col={"fuselage_ext":(150,190,240),"composite_blanc":(240,200,150)}; N={}
for f in F:
    s=float(np.array(f["n"])@d); k=np.array(col.get(f["m"],(190,220,190))); k=(k*(.55+.45*abs(s))).astype(int) if s>0 else np.array((235,110,110)); dr.polygon(q(f["P"]),fill=tuple(int(x) for x in k),outline=(40,40,40))
    for i,p in zip(f["v"],f["P"]): N[i]=p
if len(sys.argv)>6:
    for i,p in N.items():
        x,y=q([p])[0]
        if 0<x<W and 0<y<H: dr.text((x+3,y-10),str(i),fill=(0,0,160))
im.save(sys.argv[5])
