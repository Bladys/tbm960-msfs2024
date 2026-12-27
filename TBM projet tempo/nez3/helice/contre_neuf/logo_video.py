import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from marq_av import *
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
im=np.asarray(Image.open(W+"cone/c_pale.png").convert("RGB")).astype(float)
def deroule_v(r0,r1,q0,q1,ppi=60):
    R_=np.arange(r1,r0,-1/ppi); S=np.arange(q0,q1,1/ppi); J=np.zeros((len(R_),len(S),3))
    for i,r in enumerate(R_):
        ex,inn=K.section(r,80); a=ex[0]; F=(ex[-1]+inn[-1])/2; c=np.hypot(*(F-a)); u=(F-a)/c; s=(ex-a)@u; o=np.argsort(s)
        P2=np.stack([np.interp(S,s[o],ex[o,0]),np.interp(S,s[o],ex[o,1])],1); h=S<0; P2[h]=a+S[h,None]*u; X=proj(pts((P2,np.zeros((0,2))),r,b,Rb,ab),f,rv,t); x=3*((X[:,0]-151.35)/.6-40); y=3*((X[:,1]-56.76)/.6-100)
        for k_ in range(3): J[i,:,k_]=map_coordinates(im[...,k_],[y,x],order=1,cval=128)
    return J,R_,S
if __name__=="__main__":
    J,R_,S=deroule_v(15,31,-1,11); I=Image.fromarray(J.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(I)
    for r in range(16,31): y=(R_[0]-r)*60; d.line([(0,y),(I.width,y)],fill=(255,255,0) if r%5 else (255,0,0)); d.text((2,y+1),"R%d"%r,fill=(255,255,255))
    for q in range(0,11): x=(q-S[0])*60; d.line([(x,0),(x,I.height)],fill=(255,255,0)); d.text((x+2,2),str(q),fill=(255,255,255))
    # modele : logo (vert), metal (rouge), degivreur (rouge)
    rs=lambda s: K.D_STATION+K._K*s; A_=K.AUTOCOLLANT; rc=rs(A_["station"]); ex,inn=K.section(rc,60); c=np.hypot(*((ex[-1]+inn[-1])/2-ex[0])); th=np.linspace(0,2*np.pi,80)
    d.line([((A_["fraction"]*c+A_["demi_large"]*np.cos(a)-S[0])*60,(R_[0]-(rc+A_["demi_long"]*np.sin(a)))*60) for a in th],fill=(0,255,0),width=2)
    I.save("logo_video.png"); print(I.size,"modele : centre R %.2f q %.2f"%(rc,A_["fraction"]*c))
