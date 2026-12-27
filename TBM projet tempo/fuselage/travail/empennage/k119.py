# k119.py : ligne avant du tab de profondeur sur toute l'envergure : photo redressee sur la peau (dessous -1 / dessus +1) de la gouverne braquee, abscisse x, ordonnee t = a - ligne du modele (avant en haut) -> ref/q5.jpg ; k119.py vue,cote,face,braquage[,g] ...
import sys, numpy as np
from k39 import SRC, cam, ech, Image, ImageDraw
from sansblender import E
from cam45 import tourne
def bande(n,cote,face,de,x0=11,x1=70,u0=-2.0,u1=3.0,s=27,dy=0.0):
    P,c=cam(n); I=np.asarray(Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB")).astype(float); k=I.shape[1]/c["w"]; X=np.linspace(x0,x1,int((x1-x0)*s)); T=np.linspace(u1,u0,int((u1-u0)*s)); z=E.ligne_tab_prof(X)
    G=np.array([P(tourne(np.stack([cote*X,E.y_plan(X,z+t,face)+dy,z+t],1),de)) for t in T]); return X,T,ech(I,G[...,0]*k,G[...,1]*k)
if __name__=="__main__":
    L=[]
    for a in sys.argv[1:]:
        q=a.split(","); n,c,f,de=q[0],int(q[1]),int(q[2]),float(q[3]); g=float(q[4]) if len(q)>4 else .6; dy=float(q[5]) if len(q)>5 else 0; X,T,p=bande(n,c,f,de,dy=dy); lo,hi=np.percentile(p,[1,99]); im=Image.fromarray((255*np.clip((p-lo)/(hi-lo),0,1)**g).astype(np.uint8)); d=ImageDraw.Draw(im); s=im.width/(X[-1]-X[0]); h=im.height/(T[0]-T[-1])
        for x in range(12,70,1): u=(x-X[0])*s; d.line([(u,0),(u,5 if x%10 else 14)],fill=(255,0,0)); (x%10==0) and d.text((u+2,6),str(x),fill=(255,0,0))
        for t in range(-2,4): w=(T[0]-t)*h; d.line([(0,w),(10 if t else 40,w)],fill=(0,255,0),width=2)
        d.text((60,4),"%s cote %d %s %.1f"%(n,c,"dessous" if f<0 else "dessus",de),fill=(255,255,0)); L.append(im)
        Y=p.mean(-1); W=np.array([12.8,60]); M=[]
        for x in range(16,66,5):
            j=np.abs(X-x)<2.2; v=Y[:,j]; v=v-v.mean(0); v=np.median(v,1); m=np.convolve(v,np.ones(27)/27,"same"); w=np.convolve(v,np.ones(3)/3,"same")-m; o=(T<2.4)&(T>-1.5); i=np.argmin(np.where(o,w,9e9)); M.append("%d:%+.2f(%.0f)"%(x,T[i],w[i]))
        print(a," ".join(M))
    o=Image.new("RGB",(max(i.width for i in L),sum(i.height+5 for i in L))); y=0
    for i in L: o.paste(i,(0,y)); y+=i.height+5
    o.save("ref/q5.jpg",quality=92); print(o.size)
