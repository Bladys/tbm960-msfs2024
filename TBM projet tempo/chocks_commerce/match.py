# compare the brightness profile along the slope (F-HAHF, 2 photos, left and right forward blocks) with skylight shading computed on each candidate section
import sys, numpy as np, json
exec(open(sys.argv[1]+'/rect.py').read().split('L=300*mm')[0])
exec('def face2'+open(sys.argv[1]+'/rect3.py').read().split('def face2')[1].split("for ph in")[0])
O=sys.argv[2]; L=300*mm; yG=-51.69-60/25.4; yD=-49.70-60/25.4; g=np.arange(-80,80.01,.5)
def profil(o,s):
    lum=o@[.299,.587,.114]; col=o[:,:,0]-o[:,:,2]; ii=list(range(40,245,5)); c=[]
    m=np.abs(s)<22
    for i in ii:                                   # strip centre from the two half height edges of the luminance
        v=gaussian_filter1d(lum[:,i-2:i+3].mean(1),3); k0=np.where(m)[0][np.argmax(gaussian_filter1d(lum[:,i-2:i+3].mean(1),12)[m])]; h=(v[k0]+np.percentile(v,15))/2; a=k0
        while a>0 and v[a]>h: a-=1
        b=k0
        while b<len(v)-1 and v[b]>h: b+=1
        c.append((s[a]+s[b])/2)
    c=np.array(c); p=np.polyfit(ii,c,1)
    for _ in range(3): r=c-np.polyval(p,ii); k=np.abs(r)<max(1.,1.5*np.std(r)); p=np.polyfit(np.array(ii)[k],c[k],1)
    return np.mean([np.interp(g,s-np.polyval(p,i),lum[:,i]) for i in range(45,240)],0)
pr={}
for ph,dpx in (('fhahf554',(-0.6,2.2)),('fhahf651',(0.0,-0.3))):
    s,X,o=face(ph,80.35-L,80.35,-148.65,yG,-.9,1,dpx,s0=-100,s1=100,ds=.25); pr[ph,'left']=profil(o,s)
s,X,o=face2('fhahf554',-70.47-L,-70.47,-151.45,yD,1.5,1,48.,54.,27.5,s0=-100,s1=100); pr['fhahf554','right']=profil(o,s)
def ombre(pol,c0,ang,el=0):
    """sky shading of the slope whose outward normal makes ang deg with the horizontal ; returns s, value"""
    P=np.array(pol,float); A=np.roll(P,-1,0); q=[]
    for a,b in zip(P,A):
        n=max(1,int(np.hypot(*(b-a))/.5)); q+=[a+(b-a)*t/n for t in range(n)]
    q=np.array(q); c=np.array(c0); an=np.radians(ang); n=np.array([np.cos(an),np.sin(an)]); t=np.array([-n[1],n[0]]); u=(q-c)@t; h=(q-c)@n
    k=(np.abs(u)<92)&(h>h.max()-24); q=q[k]; u=u[k]; o=np.argsort(u); q,u=q[o],u[o]
    d=np.gradient(q,axis=0); nn=np.c_[d[:,1],-d[:,0]]; nn*=np.sign(nn@n)[:,None]; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    th=np.radians(np.arange(2,120,4)); D_=np.c_[np.cos(th),np.sin(th)]; v=np.zeros(len(q))
    for dd in D_:                                  # sky directions from the horizon in front to 30 deg behind the zenith ; ray blocked by another point of the contour
        m=np.array([-dd[1],dd[0]]); e=q@m; f=q@dd
        for i in range(len(q)):
            c_=nn[i]@dd
            if c_<=0: continue
            r=q-q[i]; al=r@dd; pe=r@m; 
            if not np.any((al>1.)&(np.abs(pe)<.3)): v[i]+=c_
    return u,v/len(D_)
S=json.load(open(O+'/section/section_cale_type_geneve_167x152.json')); T=json.load(open(O+'/section/section_cale_moulee_155x130.json'))
raw=np.load(sys.argv[1]+'/vmean.npy')*167/170
cand={'Vulcascot raw contour':ombre(raw,(0,0),30),'Vulcascot clean polygon':ombre(S['outline'],(0,S['hole']['z']),30)}
r=np.array([35.6,85.6])-np.array([51.2,57.6]); nn_=np.degrees(np.arctan2(-r[0]*-1,r[1])) if False else np.degrees(np.arctan2(abs(r[0]),abs(r[1])))
cand['Tarmac 155x130']=ombre(T['outline'],(np.array([35.6,85.6])+np.array([51.2,57.6]))/2,nn_)
def reg(first,pitch,n):                           # generic : n rounded ribs each side, first crest, pitch
    x=np.arange(-90,90.01,.5); y=np.zeros_like(x); 
    for sg in (1,-1):
        for i in range(n): w=1-np.abs((x-sg*(first+i*pitch))/(pitch/2))**2.5; y=np.maximum(y,3*np.clip(w,0,None))
    a=np.radians(30); n_=np.array([np.cos(a),np.sin(a)]); t=np.array([-n_[1],n_[0]]); P=np.outer(x,t)+np.outer(y,n_); P=np.vstack([P,[[-200,P[-1,1]],[-200,P[0,1]]]]); return ombre(P,(0,0),30)
for f in (20,22,24,26,28,30): cand['regular first %d pitch 12.6'%f]=reg(f,12.6,5)
M=(np.abs(g)>19)&(np.abs(g)<78)
def norm(y): y=y-gaussian_filter1d(y,24); z=y[M]; return (z-z.mean())/(z.std()+1e-9)
for key,y in pr.items():
    print(key); a=norm(y); res=[]
    for nm,(u,v) in cand.items():
        best=(-9,)
        for sc in np.arange(.95,1.061,.01):
            for dl in np.arange(-4,4.01,.5):
                w=gaussian_filter1d(np.interp(g,u*sc+dl,v),4); c=(norm(w)*a).mean(); best=max(best,(c,round(sc,2),dl))
        res.append((best,nm))
    for b,nm in sorted(res,reverse=True): print('   %-32s correlation %.2f scale %.2f shift %.1f'%(nm,*b))
