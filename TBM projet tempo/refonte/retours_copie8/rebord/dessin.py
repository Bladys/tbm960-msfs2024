exec(open("refonte/retours_copie8/rebord/croise.py",encoding="utf-8").read().split('res={}')[0]); from PIL import Image, ImageDraw, ImageOps
from scipy.optimize import brentq
aa=np.arange(-141.,-118.9,1.0); xs=lambda y,a: K.point(K.flanc(np.array([y]),np.array([a]),1))[0][0]
def F2(a,s=.19,y0=11.35,arc=.15): return y0-s*(a+130)+arc*np.clip(1-((a+130)/10.5)**2,0,1)
def H(a): return np.interp(a,[-140,-135,-120],[.80,.75,.57])
def lignes(s=.19,y0=11.35,arc=.15,dx=.36):
    y2=F2(aa,s,y0,arc); P2=np.array([[xs(y,a),y,a] for y,a in zip(y2,aa)]); P1=P2+np.c_[np.full(len(aa),dx),H(aa),0*aa]; return P2,P1
if __name__=="__main__":
    for arg in (dict(),dict(s=.18),dict(s=.18,y0=11.25,arc=.08),dict(s=.185,arc=.08,y0=11.4)):
        P2,P1=lignes(**arg); print(arg); 
        for nom,P in (("F1",P1),("F2",P2)): print("  ",nom,"N964BL",[f"{int(x)}:{e:+.0f}" for x,e in zip(proj(w2,P)[:,0],ecart(w2,C96[nom],P)) if 415<x<1135][::2]," p14",[f"{int(x)}:{e:+.0f}" for x,e in zip(proj(w1,P)[:,0],ecart(w1,C14[nom],P)) if 0<x<600][::3])
    P2,P1=lignes(s=.18,y0=11.3,arc=.10); Im=[]
    for w,ph,B,z in ((w1,"refonte/retours_copie8/photos/p14.jpg",(0,1170,660,1350),2.6),(w2,"refonte/porte6/refs/04_n964bl_face_interieure_entiere.jpg",(300,260,1160,640),2.0)):
        im=ImageOps.autocontrast(Image.open(ph).convert("L").crop(B),cutoff=1).convert("RGB"); im=im.resize((int(im.width*z),int(im.height*z)),3); d=ImageDraw.Draw(im); g=lambda P:[tuple(x) for x in (proj(w,P)-np.array(B[:2]))*z]
        for P,cl in ((G,(255,0,0)),(A,(255,150,0)),(P1,(0,220,0)),(P2,(0,200,255))): d.line(g(P),fill=cl,width=2)
        Im.append(im)
    W=Image.new("RGB",(max(i.width for i in Im),sum(i.height for i in Im)+6)); y=0
    for i in Im: W.paste(i,(0,y)); y+=i.height+6
    W.save("refonte/retours_copie8/rebord/dessin.jpg",quality=90); print("glace -> F1 en x (mm)",[(round(a),round((np.interp(a,G[:,2],G[:,0])-p[0])*25.4),round((np.interp(a,G[:,2],G[:,1])-p[1])*25.4)) for a,p in zip(aa,P1)][::4])
