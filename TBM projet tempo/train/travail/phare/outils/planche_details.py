from PIL import Image
def pan(n,ks,h):
    im=Image.open("../vues/"+n); w=(im.width-16)//3; L=[im.crop((i*(w+8),0,i*(w+8)+w,im.height)) for i in ks]; return [i.resize((int(i.width*h/i.height),h),3) for i in L]
r1=pan("c_zoom_support.jpg",(0,2),640); r2=pan("c_zoom_boulons.jpg",(0,2),900)+pan("c_zoom_barre.jpg",(0,2),900)
def rang(L):
    o=Image.new("RGB",(sum(i.width for i in L)+8*(len(L)-1),L[0].height),(255,255,255)); x=0
    for i in L: o.paste(i,(x,0)); x+=i.width+8
    return o
a,b=rang(r1),rang(r2); w=max(a.width,b.width); o=Image.new("RGB",(w,a.height+b.height+8),(255,255,255)); o.paste(a,(0,0)); o.paste(b,(0,a.height+8)); print(o.size); o.save("../vues/c_details.jpg",quality=92)
