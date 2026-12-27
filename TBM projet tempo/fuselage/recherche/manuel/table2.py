import numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import profil, largeur
S=10.736/577.3; X0=21.2; YA=163.1; YG=240.4       # side view
T=10.736/510.1; Y0=109.8; W=0.0210                # top view
def inr(x,rs): return any(a<=x<=b for a,b in rs)
xs=np.arange(20,600)
top=[];bot=[]
badtop=[(44.5,58.5),(266,274),(356,372),(540,600)]
badbot=[(41,63),(92,121),(166,173),(255,318),(373,392),(412,421),(428,501)]
for x in xs:
    if not inr(x,badtop):
        t=profil.edge(int(x),2,236,1); top.append((x,t))
    if not inr(x,badbot):
        b=profil.edge(int(x),236,2,-1); bot.append((x,b))
top=np.array(top);bot=np.array(bot)
top=top[~np.isnan(top[:,1])];bot=bot[~np.isnan(bot[:,1])]
np.save('top12.npy',top);np.save('bot12.npy',bot)
# fuselage crease below the dorsal fin, read on the enlarged picture
cre=np.array([(383.3,110.0),(416.7,111.3),(450,113.0),(483.3,114.2),(516.7,115.3),(531.7,115.8),(598,119.0)])
hw=[]
for y in range(110,620):
    if inr(y,[(131,146),(155,183),(289,389),(562,614)]): continue
    l=largeur.edge(y,250,330,1); r=largeur.edge(y,395,300,-1)
    if not np.isnan(l) and not np.isnan(r): hw.append((y,(r-l)/2))
hw=np.array(hw)
np.save('hw13.npy',hw)
print('s_tip arm.55 arm.41 | z_top z_bot(ground) | rel axis top bot | depth | half width')
for arm in np.arange(0.75,11.3,0.25):
    s=arm-0.55
    px=X0+s/S; py=Y0+s/T
    t=np.interp(px,top[:,0],top[:,1]); b=np.interp(px,bot[:,0],bot[:,1]); h=np.interp(py,hw[:,0],hw[:,1])*W
    c=np.interp(px,cre[:,0],cre[:,1]) if px>383.3 else np.nan
    f=lambda y:(YG-y)*S
    a=lambda y:(YA-y)*S
    print(f'{s:6.2f} {arm:6.2f} {s+.41:6.2f} | {f(t):6.3f} {f(b):6.3f} | {a(t):6.3f} {a(b):6.3f} crease {a(c):6.3f} | {(b-t)*S:6.3f} | {h:6.3f} px {px:6.1f}/{py:6.1f}')
