# tables du tube gauche ajuste : ecrit les listes arrondies, controle du bord de sortie et des distances
import aj_g2 as A, numpy as np, json, sys
from commun import *
p=np.load(MOI+"/aj_g2.npy"); CU=A.ecrit(p); r,R,BO=A.ecarts(p); A.dit("ajuste",r)
print("AXE",[tuple(round(float(v),2) for v in q) for q in PC.AXE_ECH[1]]); print("HAUT",PC.HAUT_ECH[1][0],np.round(PC.HAUT_ECH[1][1],2)); print("LARG",np.round(PC.LARG_ECH[1][1],2)); print("COUPE",[tuple(round(float(v),2) for v in q) for q in PC.COUPE_ECH[1]])
print("bord : x %.2f..%.2f s %.2f..%.2f y %.2f..%.2f"%(BO[:,0].min(),BO[:,0].max(),(-3.85-BO[:,2]).min(),(-3.85-BO[:,2]).max(),BO[:,1].min(),BO[:,1].max()))
im=Image.new("RGB",(2010,1500),(0,0,0)); x=0
cases=[("n330kt",(0,0)),("n960dh",(1005,0)),("juco",(0,750)),("wab3",(1005,750))]
for ph,(ox,oy) in cases:
    O=A.OP[ph]; e=A.EP[ph]; x0,y0=O.min(0)-1.5*e; x1,y1=O.max(0)+1.5*e; w=max(x1-x0,(y1-y0)*1000/745); h=w*745/1000; z=1000/w; c=crop(ph,(x0,y0,w,h),1000,1.4); d=ImageDraw.Draw(c); T=lambda X:[tuple(q) for q in (proj(ph,np.array(X))[:,:2]-[int(x0),int(y0)])*z]
    for q in R[::2]:
        if abs(q[:,0]).max()>14.4: d.line(T(np.vstack([q,q[:1]])),fill=(0,255,0),width=1)
    d.line(T(np.vstack([BO,BO[:1]])),fill=(255,0,0),width=2); d.line(T([sur(PC.DEC_S+PC.DEC_R*math.cos(t),PC.DEC_Y+PC.DEC_R*math.sin(t),1) for t in np.linspace(0,2*math.pi,90)]),fill=(255,0,255),width=2)
    for u,v in (O-[int(x0),int(y0)])*z: d.ellipse((u-3,v-3,u+3,v+3),outline=(255,255,0),width=1)
    im.paste(c,(ox,oy))
im.save(MOI+"/vues/aj_g2.jpg",quality=90)
