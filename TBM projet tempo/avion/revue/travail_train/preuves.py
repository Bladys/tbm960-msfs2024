from PIL import Image,ImageDraw,ImageFont
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_train/"; F=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",20)
def planche(nom,L,h=620):
    I=[]
    for t,f,b in L:
        im=Image.open(f).convert("RGB")
        if b: im=im.crop(b)
        im=im.resize((max(1,int(im.width*h/im.height)),h),Image.LANCZOS); c=Image.new("RGB",(im.width,h+28),"white"); c.paste(im,(0,28)); ImageDraw.Draw(c).text((5,3),t,fill="black",font=F); I.append(c)
    P=Image.new("RGB",(sum(i.width+8 for i in I),h+28),"white"); x=0
    for i in I: P.paste(i,(x,0)); x+=i.width+8
    P.save(T+nom); print(nom,P.size)
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
planche("p_charniere_ar.png",[("modele d03",T+"d03_fente.png",(1020,270,1330,640)),("modele d24",T+"d24_charniere_ar.png",(380,420,900,900)),("photo porte_g_ext_1820",W+"train/photos/porte_g_ext_1820.jpg",None)])
planche("p_bords.png",[("d23",T+"d23_bords.png",(230,0,660,350)),("d03 fente droite",T+"d03_fente.png",(490,650,790,940))],560)
