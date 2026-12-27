# rang.py vue v1,v2,... : positions (px de la photo) des bords francs de chaque rang, photo et rendu
import sys, json, numpy as np
from PIL import Image
SRC={"nx":"photos/aero25_833_960.jpg","p2":"photos/n2pd_4210_3840.jpg","bl":"photos/bl7c0508_orig.jpg","ri":"photos/riat19_orig.jpg","ds":"photos/dfbnv_sep_orig.jpg","g45":"g960/p45_1.png"}
q=json.load(open("cams.json"))["vues"][sys.argv[1]]; I=np.asarray(Image.open("../../recherche/empennage/"+SRC[q["photo"]]).convert("RGB")).astype(float); r=Image.open("vues/r_%s.png"%sys.argv[1]).convert("RGB"); k=r.size[0]/q["w"]; R=np.asarray(r).astype(float)
def bords(L,s,seuil):
    g=np.abs(np.gradient(L,axis=0)).sum(1); n=len(g); P=[(i,g[i]) for i in range(2,n-2) if g[i]>seuil and g[i]==g[i-2:i+3].max()]; return [(round(i/s,1),int(v)) for i,v in P]
for v in map(int,sys.argv[2].split(",")):
    a=I[v-2:v+3,int(q["x0"]):int(q["x0"]+q["w"])].mean(0); j=int((v-q["y0"])*k); b=R[max(j-2,0):j+3].mean(0)
    print(v,"photo",[(q["x0"]+x,g) for x,g in bords(a,1,14)]); print("    rendu",[(round(q["x0"]+x,1),g) for x,g in bords(b,k,5)])
