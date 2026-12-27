# k98.py : bord de fuite de la profondeur, photo et rendu l'un sous l'autre, redressés : k98.py vue,deg,cote,X0,X1,haut,bas[,z] …
import sys,json
from k94 import *
VU=json.load(open("cams.json"))["vues"]
def rendu(v):
    q=VU[v]; n=q["photo"]; I=Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB"); k=I.size[0]/cam(n)[1]["w"]; o=Image.new("RGB",I.size); r=Image.open("vues/r_%s.png"%v).convert("RGB").resize((round(q["w"]*k),round(q["h"]*k)),Image.LANCZOS); o.paste(r,(round(q["x0"]*k),round(q["y0"]*k))); return o
if __name__=="__main__":
    L=[]
    for a in sys.argv[1:]:
        t=a.split(","); n=VU[t[0]]["photo"]; p=[float(s) for s in t[1:7]]; z=float(t[7]) if len(t)>7 else 6
        L+=[bande(n,*p,z=z,trait=False),bande(n,*p,z=z,trait=False,g=1,IM=rendu(t[0]))]
    colle(L)
