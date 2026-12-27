# pas des cannelures : spectre des profils horizontaux dans chaque optique (haut, bas), plan L de la photo de face
from repere import *
PAS_X,PAS_Y,CX,CY=.9396,.8175,-.005,.023; OPT=[(CX+PAS_X*i,CY+PAS_Y*j) for i,j in ((-1,1),(0,1),(1,1),(-1.5,0),(1.5,0),(-1,-1),(0,-1),(1,-1))]
ppp=600; F=np.arange(4,34,.25); tot={}
for zone,(a,b) in dict(haut=(.17,.34),milieu_bas=(-.34,-.17)).items():
    S=np.zeros(len(F))
    for k,(x,y) in enumerate(OPT):
        w=.38; im=plan(x-w,y+a,x+w,y+b,ppp).mean(2) if a<b else None; s=np.zeros(len(F)); u=(np.arange(im.shape[1])+.5)/ppp-w; h=np.hanning(len(u))
        for l in im[::4]:
            p=l-np.convolve(l,np.ones(121)/121,"same"); p=(p-p.mean())*h; s+=np.abs(np.array([(p*np.exp(-2j*np.pi*f*u)).sum() for f in F]))
        s/=np.median(s); S+=s; m=[i for i in range(1,len(F)-1) if s[i]>s[i-1] and s[i]>s[i+1]]; m=sorted(m,key=lambda i:-s[i])[:4]; print(zone,k," ".join("%.1f/in (pas %.4f) x%.1f"%(F[i],1/F[i],s[i]) for i in m))
    m=[i for i in range(1,len(F)-1) if S[i]>S[i-1] and S[i]>S[i+1]]; m=sorted(m,key=lambda i:-S[i])[:6]; print("== %s : "%zone+" ".join("%.1f/in (pas %.4f) x%.1f"%(F[i],1/F[i],S[i]/8) for i in m))
