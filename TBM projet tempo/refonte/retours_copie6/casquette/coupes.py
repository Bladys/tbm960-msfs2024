# coupes.py <sortie.png> <axe y|a|x> v1,v2,... [neuf=fichier.npz] [cote=g|d] [cad=u0,u1,v0,v1] [px=pixels par pouce]
import sys, numpy as np; from PIL import Image, ImageDraw, ImageFont
A=sys.argv; opt={k:v for k,v in (a.split("=") for a in A[4:])}; Z=np.load("zone.npz"); c=1 if opt.get("cote","g")=="g" else -1
G=[("casquette",(0,0,0),lambda k:"CKP_COQUE__CUIR" in k),("coque autre",(130,130,130),lambda k:"|CKP_COQUE|" in k),("planche",(0,0,255),lambda k:("PLANCHE" in k and "COLL" not in k) or "GAU_0" in k),("paroi PP6",(255,140,0),lambda k:k.startswith("CAB|CABINE_MESH")),("porte mobile",(230,0,0),lambda k:k.startswith("POR|PORTE_PILOTE_MESH")or"PENE" in k),("portes fixes",(200,0,200),lambda k:k.startswith("POR|PORTES_MESH")),("verre",(0,180,200),lambda k:"PARE_BRISE" in k and "FUS" in k),("tole",(200,200,200),lambda k:(k.startswith("FUS")and"PARE_BRISE" not in k) or "FOND_TOLE" in k)]
S=[(n,co,np.concatenate([Z[k] for k in Z.files if f(k)])*[c,1,1]) for n,co,f in G]
if "neuf" in opt: S.append(("NEUVE",(0,200,0),np.load(opt["neuf"])["T"]*[c,1,1]))
if "sans" in opt: S=[s for s in S if s[0] not in opt["sans"].split("+")]
ax={"x":0,"y":1,"a":2}[A[2]]; vs=[float(v) for v in A[3].split(",")]; nc=min(int(opt.get("col",4)),len(vs)); nl=-(-len(vs)//nc)
u=[float(x) for x in opt.get("cad","18,26,-121,-104" if ax==1 else "14,26,10,24" if ax==2 else "-122,-96,10,24").split(",")]; s=float(opt.get("px",45)); w,h=int((u[1]-u[0])*s),int((u[3]-u[2])*s); im=Image.new("RGB",(nc*(w+8),nl*(h+8)),(90,90,90)); f_=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",15)
o=[i for i in range(3) if i!=ax]; o=o if ax!=0 else [2,1]
for i,v in enumerate(vs):
    p=Image.new("RGB",(w,h),(255,255,255)); d=ImageDraw.Draw(p); X=lambda q:tuple(((q-[u[0],u[2]])*[s,-s]+[0,h]).ravel())
    for g in range(int(np.ceil(u[0])),int(u[1])+1): d.line([((g-u[0])*s,0),((g-u[0])*s,h)],fill=(228,228,228)); d.text(((g-u[0])*s+2,h-18),str(g),fill=(150,150,150),font=f_)
    for g in range(int(np.ceil(u[2])),int(u[3])+1): d.line([(0,h-(g-u[2])*s),(w,h-(g-u[2])*s)],fill=(228,228,228)); d.text((2,h-(g-u[2])*s),str(g),fill=(150,150,150),font=f_)
    for n,co,T in S:
        e=T[:,:,ax]-v; g=(e.min(1)<0)&(e.max(1)>0); T2,e=T[g],e[g]
        for t,q in zip(T2,e):
            l=[t[a]+(t[b]-t[a])*(q[a]/(q[a]-q[b])) for a,b in ((0,1),(1,2),(2,0)) if q[a]*q[b]<0]
            if len(l)==2: d.line(X(np.array(l)[:,o]),fill=co,width=3 if n in("casquette","NEUVE") else 1)
    d.text((40,4),"%s = %.2f"%(A[2],v),fill=(0,0,0),font=f_)
    if i==0: [d.text((w-120,4+16*k),n,fill=co,font=f_) for k,(n,co,_) in enumerate(S)]
    im.paste(p,((i%nc)*(w+8),(i//nc)*(h+8)))
im.save(A[1]); print(im.size)
