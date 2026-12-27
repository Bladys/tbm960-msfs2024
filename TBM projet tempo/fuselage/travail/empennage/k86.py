# k86.py : contour du dessus du plan + profondeur : photo contre maillage rendu seul (cadres p2_long, bl_long, bl_lond)
import numpy as np, json, sys
from PIL import Image, ImageDraw
from k39 import cam, ech, SRC, VU
def contour(v):
    r=np.asarray(Image.open("vues/r_%s.png"%v).convert("RGB")).astype(float); q=VU[v]; k=r.shape[1]/q["w"]; g=np.abs(r[3:]-r[:-3]).sum(-1); m=g>16; j=np.argmax(m,axis=0)+2; ok=m.any(0); return q["x0"]+(np.arange(r.shape[1])+.5)/k, np.where(ok,q["y0"]+j/k,np.nan)
if __name__=="__main__":
    n,X0,X1,N=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); X,Y=contour(n); A=np.asarray(Image.open("../../recherche/empennage/photos/"+SRC[VU[n]["photo"]]).convert("RGB")).astype(float); H=[]
    for i in range(N):
        a=X0+(X1-X0)*i/N; b=X0+(X1-X0)*(i+1)/N; XX=np.linspace(a,b,1900); m=np.interp(XX,X[~np.isnan(Y)],Y[~np.isnan(Y)]); s=float(sys.argv[5]) if len(sys.argv)>5 else 8; dn=float(sys.argv[6]) if len(sys.argv)>6 else 10; T=np.arange(-dn,dn+6,1/s); G=ech(A,np.broadcast_to(XX,(len(T),1900)),m[None]+T[:,None]); im=Image.fromarray((255*(G/255)**.75).clip(0,255).astype(np.uint8)); D=ImageDraw.Draw(im); D.line([(0,dn*s),(1900,dn*s)],fill=(255,0,0))
        for t in range(-int(dn),int(dn)+6,5): D.line([(0,(t+dn)*s),(14,(t+dn)*s)],fill=(0,255,0))
        for k in range(0,1900,190): D.text((k,2),"%d"%XX[k],fill=(255,255,0))
        H.append(im); B_=np.asarray(Image.open("vues/r_%s.png"%n).convert("RGB")).astype(float); q=VU[n]; kr=B_.shape[1]/q["w"]; G=ech(B_,np.broadcast_to((XX-q["x0"])*kr-.5,(len(T),1900)),(m[None]+T[:,None]-q["y0"])*kr-.5); im=Image.fromarray(G.clip(0,255).astype(np.uint8)); ImageDraw.Draw(im).line([(0,dn*s),(1900,dn*s)],fill=(255,0,0)); H.append(im)
    o=Image.new("RGB",(1900,sum(i.height+6 for i in H))); y=0
    for i in H: o.paste(i,(0,y)); y+=i.height+6
    o.save("ref/q5.jpg",quality=92); print(o.size)
