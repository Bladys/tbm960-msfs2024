"""contours, joints de mastic et vis projetes sur une photo : vlig3.py vue x0,y0,x1,y1 cote sortie [dx,dy]"""
import sys; A=sys.argv[1:]
from coin3 import *
z=np.load(V+"verriere_propose.npz"); import surface_fuselage as S; S._V=tuple(z[k] for k in ("th","a","R","sth","sa")); F._MEMO.clear()
v=A[0]; b=[float(t) for t in A[1].split(",")]; cote=int(A[2]); dx,dy=[float(t) for t in A[4].split(",")] if len(A)>4 else (0,0)
JO=[K0.point(T.serre(c,.4,.4,False)) for c,l,_ in ns["joints_cadre"]()]
VI=np.array(json.load(open(V+"vis_h.json"))) if __import__("os").path.exists(V+"vis_h.json") else np.zeros((0,3))
q=PH["vues"][v]; c=PH["cameras"][q["photo"]]; im=Image.open(V+"vues/p_%s.jpg"%v).convert("RGB"); Z=im.width/q["w"]; k=1600/(b[2]-b[0]); cr=im.crop([int(t) for t in b]).resize((1600,int((b[3]-b[1])*k)),Image.LANCZOS); o=cr.copy(); d=ImageDraw.Draw(o); f=lambda X:((proj(c,X)-[q["x0"],q["y0"]])*Z-[b[0]-dx,b[1]-dy])*k
vu=lambda X:((X-np.array(c["pos"]))*K0.normale(K0.de_points(X))).sum(1)<0
for L in JO:
    p=f(L); m=vu(L)
    for i in range(len(p)-1):
        if m[i] and m[i+1]: d.line([tuple(p[i]),tuple(p[i+1])],fill=(0,255,0),width=1)
for nom in ("pare_brise_g","pilote","vitre_pilote","pare_brise_d","vitre_droite"):
    kk,cc=F.contour(nom); cc=T.serre(cc,.4,.4); X=kk.point(cc); X=np.r_[X,X[:1]]; p=f(X); m=vu(X)
    for i in range(len(p)-1):
        if m[i] and m[i+1]: d.line([tuple(p[i]),tuple(p[i+1])],fill=(0,220,255),width=1)
if len(VI):
    for x,m in zip(f(VI),vu(VI)):
        if m: d.ellipse((x[0]-6,x[1]-6,x[0]+6,x[1]+6),outline=(255,60,0),width=2)
for i in range(int(b[0]//50+1)*50,int(b[2]),50): d.line([((i-b[0])*k,0),((i-b[0])*k,8)],fill=(255,255,255)); d.text(((i-b[0])*k+2,8),str(i),fill=(255,255,255))
for i in range(int(b[1]//50+1)*50,int(b[3]),50): d.line([(0,(i-b[1])*k),(8,(i-b[1])*k)],fill=(255,255,255)); d.text((10,(i-b[1])*k-5),str(i),fill=(255,255,255))
hz=len(A)>5 and A[5]=="cote"; r=Image.new("RGB",(3206,cr.height) if hz else (1600,cr.height*2+6)); r.paste(cr,(0,0)); r.paste(o,(1606,0) if hz else (0,cr.height+6)); r.save(V+"vues/"+A[3]); print(r.size,"echelle",k)
