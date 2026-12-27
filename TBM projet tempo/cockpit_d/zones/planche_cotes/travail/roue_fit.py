import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("roue_mes2.py",encoding="utf-8").read().split("# lectures sur 03e")[0])
from PIL import Image
q0=O.proj(O.C["E"],O.Pinv(O.H_de("bas",np.array([-235,-165,-165,-235.]),np.array([-80,-80,-5,-5.]),0.0))); x0,y0=q0.min(0); e=1500/(q0.max(0)[0]-x0)
wa=int(1500*1500/1630); de=lambda X,Y:(np.array([X*2695/2576-wa-8,Y*1500/1434])/(1500/1721))/e+(x0,y0)
EO=dict(g=de(1882,380),lim=de(2395,400),dr=de(2480,380),hub=de(2082,380),haut=de(2190,37),bas=de(2160,722)); h=lambda a,b:(400+(a-147)/4.885,100+(b-245)/4.885)
O3=dict(g=h(1148,1640)[0],lim=h(1246,1640)[0],dr=700+(86-47.5)/4.725)
def cer(F,x,yc,zc,r): return F(np.c_[np.full(721,x),yc+r*np.sin(t),zc+r*np.cos(t)])
def joue(F,s,x,yc,zc,B,d): return np.vstack([cer(F,x+s*(B+(d-B)*np.sin(a)),yc,zc,9+7.7*np.cos(a)) for a in np.linspace(0,1.4,9)])
def res(w,brut=False):
    x,zc,yE,y3,B,d,R=w; Rb=R-.35
    A,C,D=cer(PE,x-B,yE,zc,Rb),cer(PE,x+B,yE,zc,Rb),cer(PE,x,yE,zc,R); J=joue(PE,-1,x,yE,zc,B,d); H=PE(np.array([[x-d+.7,yE,zc]]))[0]; T=np.vstack([A,C,D,J])
    r=[(T[:,0].min()-EO["g"][0])/3.98,(A[:,0].max()-EO["lim"][0])/3.98,(T[:,0].max()-EO["dr"][0])/3.98,(H[0]-EO["hub"][0])/3.5,(H[1]-EO["hub"][1])/5.24,(T[:,1].min()-EO["haut"][1])/5.24,(T[:,1].max()-EO["bas"][1])/5.24]
    A,C,D=cer(P3,x-B,y3,zc,Rb),cer(P3,x+B,y3,zc,Rb),cer(P3,x,y3,zc,R); J=joue(P3,1,x,y3,zc,B,d); T=np.vstack([A,C,D,J])
    s=[(T[:,0].min()-O3["g"])/2.69,(C[:,0].min()-O3["lim"])/2.69,(T[:,0].max()-O3["dr"])/2.69]
    return np.array(r+s) if brut else np.r_[np.array(r)/.3,np.array(s)/.8,(x-.5)/.8,(y3-6)/5]
s=least_squares(res,[.6,27,-6,6,3,8.5,17.3]); print("x' (depuis u -212.4) %.2f zc %.2f yc E %.2f 03e %.2f demi-bande %.2f d %.2f R %.2f"%tuple(s.x)); print("ecarts mm : E",res(s.x,True)[:7].round(2),"03e",res(s.x,True)[7:].round(2))
print("modele actuel : ",res([.6,26.8,-6.2,6,3.5,8.4,17.5],True).round(2))
