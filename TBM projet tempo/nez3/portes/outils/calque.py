"""Dessine la porte ouverte (contour, stations) sur une image. calque.py image angle x0,y0,w,h sortie [largeur]"""
from tri import *
from PIL import Image, ImageDraw
def lignes(im, ang, d=.14, dx=0.0):
    out=[]; L=np.linspace(4.0,29.3,60)
    yb=lambda s: PC.abscisse(s,y=PC.yd(s))
    def tr(P): return proj(im, PC.tourne_porte(np.array(P),1,ang))
    out.append(((255,0,0),tr([PC.pt(float(PC.sl(l,1))+PC.JEU,l,1,0) for l in L if l<=yb(33)])))
    out.append(((255,0,0),tr([PC.pt(s,yb(s),1,0) for s in np.linspace(33,69.3,50)])))
    out.append(((255,0,0),tr([PC.pt(float(PC.sarl(l)),l,1,0) for l in L if l<=yb(69)])))
    for s,c in ((36,(0,255,255)),(38.7,(0,255,255)),(51.1,(255,255,0)),(53.6,(255,255,0)),(66.3,(0,255,0)),(68.7,(0,255,0))): out.append((c,tr([PC.pt(s,l,1,d) for l in L if l<yb(s)])))
    for y in (1,2,3,4): out.append(((255,120,255),tr([PC.pt(s,PC.abscisse(s,y=PC.yd(s)+y),1,d) for s in np.linspace(33,69,50)])))
    return out
def dessine(im, ang, box, sortie, larg=1500, image=None):
    f=image or W+"/compartiment/video/%s.jpg"%im; I=Image.open(f).convert("RGB"); x,y,w,h=box; k=larg/w; J=Image.new("RGB",(larg,int(h*k)),(90,90,90)); C=I.crop((int(x),int(y),int(x+w),int(y+h))).resize((larg,int(h*k)),Image.LANCZOS); J.paste(C,(0,0)); D=ImageDraw.Draw(J)
    for c,q in lignes(im,ang):
        q=q[q[:,2]>5]; D.line([((a-x)*k,(b-y)*k) for a,b,_ in q],fill=c,width=1)
    J.save(sortie,quality=92)
if __name__=="__main__":
    im,ang,b,o=sys.argv[1:5]; dessine(im,float(ang),tuple(map(float,b.split(","))),o,int(sys.argv[5]) if len(sys.argv)>5 else 1500)
