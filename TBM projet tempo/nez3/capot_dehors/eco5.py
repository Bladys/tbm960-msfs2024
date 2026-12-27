from commun import *
L=[]
for ph,g in (("fhahf554",1.8),("fhahf651",1.8),("n960dh",1.5),("n330kt",1.6),("usine",1.5),("oeemh",1.5)):
    c=1; q=np.array([proj(ph,sur(s,y)[None])[0,:2] for s in (11,28) for y in (-2.5,-12.8)]); x0,y0=q.min(0); x1,y1=q.max(0); w=x1-x0; h=y1-y0; im=crop(ph,(x0,y0,w,h),1000,g); d=ImageDraw.Draw(im); z=1000/w
    T=lambda X:[tuple(v) for v in (proj(ph,np.array(X))[:,:2]-[int(x0),int(y0)])*z]
    d.line(T([sur(22.35,y) for y in np.arange(-11.2,-3.2,.5)]),fill=(0,255,0),width=1); d.line(T([PC.pt(23.64,PC.abscisse(23.64,y=y),1,1.65) for y in np.arange(-11.2,-3.2,.5)]),fill=(255,255,0),width=1)
    d.text((5,5),"%s  vert s 22,35 a fleur ; jaune s 23,64 a 1,65 dessous"%ph,fill=(255,0,0)); L.append(im); print(ph,"%.1f px/in d'origine"%ech(ph,sur(22,-7)),im.size)
H=max(i.height for i in L); o=Image.new("RGB",(2010,(H+8)*3)); 
for k,i in enumerate(L): o.paste(i,((k%2)*1005,(k//2)*(H+8)))
o.save(MOI+"/vues/eco_levre.jpg",quality=90); print(o.size)
