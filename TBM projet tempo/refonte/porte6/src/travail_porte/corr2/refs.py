from PIL import Image
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/refs/"
L=[("15_tbm900_reel_accoudoir_poche.jpg",(.6,.5,1,1)),("04_n964bl_face_interieure_entiere.jpg",(.7,.2,1,.8))]
s=Image.new("RGB",(1500,760)); x=0
for f,b in L:
    im=Image.open(T+f).convert("RGB"); print(f,im.size); w,h=im.size; im=im.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h))); k=min(740/im.size[0],760/im.size[1]); im=im.resize((int(im.size[0]*k),int(im.size[1]*k))); s.paste(im,(x,0)); x+=750
s.save(T+"../src/travail_porte/corr2/refs.jpg",quality=88)
