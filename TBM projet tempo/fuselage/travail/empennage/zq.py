# zq.py x0,y0,x1,y1 (par vue, en px de la vue 1200x936) : agrandit photo | contours pour hf kt pg dh -> ref/zq.jpg ; usage : zq.py hf:640,330,820,400 pg:...
import sys; from PIL import Image, ImageFilter
D="../../vues_fus/%s_queue.jpg"; L=[]
for a in sys.argv[1:]:
    v,b=a.split(":"); b=[float(q) for q in b.split(",")]; p=Image.open(D%v).convert("RGB"); r=Image.open("vues/r_%s_queue.png"%v).convert("RGB"); kx,ky=r.width/p.width,r.height/p.height; w=940; h=int(w*(b[3]-b[1])/(b[2]-b[0]))
    P=p.transform((w,h),Image.EXTENT,tuple(b),Image.BICUBIC); R=r.transform((w,h),Image.EXTENT,(b[0]*kx,b[1]*ky,b[2]*kx,b[3]*ky),Image.BICUBIC); L.append((P,R))
o=Image.new("RGB",(1890,sum(p.height+6 for p,_ in L))); y=0
for p,r in L: o.paste(p,(0,y)); o.paste(r,(950,y)); y+=p.height+6
o.save("ref/zq.jpg",quality=90); print(o.size)
