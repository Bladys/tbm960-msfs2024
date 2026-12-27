import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from marq_av import *
from PIL import Image, ImageDraw
print("bout (saumon) :",[inv(P) for P in [(80,117.3),(100,117.7),(120,120),(140,122.3),(155,125)]])
print("fin du bouclier :",inv((178.3,358.3)))
# modele projete avec la meme camera : lignes du modele sur l'image de la video
im=Image.open(W+"cone/c_pale.png").convert("RGB"); print("c_pale",im.size)
def px(r,q):
    X=proj(pts((surf(r,q)[0][None],np.zeros((0,2))),r,b,Rb,ab),f,rv,t)[0]; P=((X[0]-151.35)/.6,(X[1]-56.76)/.6); return P
k=4.5; box=(40,110,430,520); I=im.crop((3*(box[0]-40),3*(box[1]-100),3*(box[2]-40),3*(box[3]-100))).resize((int((box[2]-box[0])*k),int((box[3]-box[1])*k)),3); d=ImageDraw.Draw(I); s=im.size
print("echelle : c_pale est-il dans le repere P ?", s)
def L(pt,col):
    P=[((x-box[0])*k,(y-box[1])*k) for x,y in pt]; d.line(P,fill=col,width=2)
rr=np.linspace(23.3,43.3,40); L([px(r,.5) for r in rr],(0,255,0)); L([px(r,float(np.interp((r-2.5)/.97727,[21.3,44],[.098,.13]))*surf(r,1)[1]) for r in rr],(255,0,0))
A,B=res(w,lambda r:0.,True)[5:7]
L([((x-151.35)/.6,(y-56.76)/.6) for x,y in A],(0,200,255)); L([((x-151.35)/.6,(y-56.76)/.6) for x,y in B],(0,200,255))
st=np.array([(5,.50),(12,.47),(16.4,.436),(18.15,.385),(20.3,.345),(21.7,.325)]); rr=np.linspace(11.5,23.4,30); L([px(r,float(np.interp((r-2.5)/.97727,st[:,0],st[:,1]))*surf(r,1)[1]) for r in rr],(255,0,0)); L([px(r,2.7) for r in rr],(0,255,0))
I.save("video_av_lignes.png"); print(I.size)
