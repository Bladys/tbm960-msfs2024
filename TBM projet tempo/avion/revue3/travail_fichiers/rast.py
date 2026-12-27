import numpy as np,time
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
TEX='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/texture/'
_T={}
def tex(nom,taille=None,dos=TEX):
    k=(nom,taille,dos)
    if k not in _T:
        im=Image.open(dos+nom)
        if taille: im=im.resize((taille,taille),Image.BOX)
        _T[k]=np.asarray(im.convert('RGBA')).astype(np.float32)/255
    return _T[k]
def cam(oeil,cible,fov_v,w,h,haut=(0,1,0)):
    """repere glTF : x gauche avion, y haut, z nez ; renvoie fonction projection. image: x vers la droite"""
    o=np.array(oeil,float);f=np.array(cible,float)-o;f/=np.linalg.norm(f)
    r=np.cross(f,np.array(haut,float));r/=np.linalg.norm(r);u=np.cross(r,f)
    foc=h/2/np.tan(np.radians(fov_v)/2)
    return dict(o=o,f=f,r=r,u=u,foc=foc,w=w,h=h)
def rendre(prims,c,mats=None,lum=(0.35,0.8,0.5),fond=(0.62,0.70,0.80),cull=True,mode='tex',tt=2048,amb=0.45,near=0.02,verre=True,dos=TEX,double=()):
    """prims: liste dict P N uv I mat ; rend image float HxWx3 ; id image, prof"""
    w,h=c['w'],c['h'];Z=np.full(w*h,np.inf,np.float32);TRI=np.full(w*h,-1,np.int64)
    offs=[];Ps=[];Ns=[];Us=[];Is=[];Mi=[];Pi=[]
    nm=[];o=0
    for k,p in enumerate(prims):
        Ps.append(p['P']);Ns.append(p['N']);Us.append(p['uv']);Is.append(p['I']+o);o+=len(p['P'])
        if p['mat'] not in nm: nm.append(p['mat'])
        Mi.append(np.full(len(p['I']),nm.index(p['mat'])));Pi.append(np.full(len(p['I']),k))
    P=np.concatenate(Ps);N=np.concatenate(Ns);U=np.concatenate(Us);I=np.concatenate(Is);Mi=np.concatenate(Mi);Pi=np.concatenate(Pi)
    d=P-c['o'];z=d@c['f'];x=d@c['r'];y=d@c['u']
    zz=np.maximum(z,1e-6);sx=(w/2+c['foc']*x/zz);sy=(h/2-c['foc']*y/zz)
    tz=z[I];ok=(tz>near).all(1)
    ax,ay=sx[I],sy[I]
    ok&=(ax.max(1)>=0)&(ax.min(1)<w)&(ay.max(1)>=0)&(ay.min(1)<h)
    ar=(ax[:,1]-ax[:,0])*(ay[:,2]-ay[:,0])-(ax[:,2]-ax[:,0])*(ay[:,1]-ay[:,0])
    # face avant glTF = anti-horaire vue ; ici y ecran vers le bas -> aire negative
    front=ar<0
    vit=np.array([m in('TBM960_HUBLOTS','TBM960_PARE_BRISE','TBM960_GLACE_FEUX','TBM960_GLACE_PHARE','TBM960_ETIQUETTES','Registration_Number') for m in nm])
    inv=np.array([m=='TBM960_COLLISION' for m in nm]);dbl=np.array([m in('TBM960_TAMIS',)+tuple(double) for m in nm])
    ok&=~inv[Mi]
    if cull: ok&=front|dbl[Mi]
    def passe(sel):
        ids=np.nonzero(sel)[0]
        x0=np.clip(np.floor(ax[ids].min(1)-0.5),0,w-1).astype(int);x1=np.clip(np.ceil(ax[ids].max(1)),0,w-1).astype(int)
        y0=np.clip(np.floor(ay[ids].min(1)-0.5),0,h-1).astype(int);y1=np.clip(np.ceil(ay[ids].max(1)),0,h-1).astype(int)
        sw=x1-x0+1;sh=y1-y0+1;tail=np.maximum(sw,sh)
        lim=[1,2,3,4,6,8,12,16,24,32,48,64,96,128,192,256,512,1024,4096]
        pr=0
        for L in lim:
            g=(tail<=L)&(tail>pr);pr=L
            if not g.any(): continue
            gi=np.nonzero(g)[0];pas=max(1,int(3e6//(L*L)))
            for s in range(0,len(gi),pas):
                q=gi[s:s+pas];t=ids[q]
                mw=int(sw[q].max());mh=int(sh[q].max())
                gx=x0[q][:,None,None]+np.arange(mw)[None,None,:];gy=y0[q][:,None,None]+np.arange(mh)[None,:,None]
                px=gx+0.5;py=gy+0.5
                X=ax[t];Y=ay[t];A=ar[t][:,None,None]
                A=np.where(np.abs(A)<1e-12,1e-12,A)
                b0=((X[:,1,None,None]-px)*(Y[:,2,None,None]-py)-(X[:,2,None,None]-px)*(Y[:,1,None,None]-py))/A
                b1=((X[:,2,None,None]-px)*(Y[:,0,None,None]-py)-(X[:,0,None,None]-px)*(Y[:,2,None,None]-py))/A
                b2=1-b0-b1
                e=-1e-6
                m=(b0>=e)&(b1>=e)&(b2>=e)&(gx<=x1[q][:,None,None])&(gy<=y1[q][:,None,None])
                iz=1/z[I[t]];zi=1/(b0*iz[:,0,None,None]+b1*iz[:,1,None,None]+b2*iz[:,2,None,None])
                k=np.nonzero(m)
                if len(k[0])==0: continue
                pix=(np.broadcast_to(gy,m.shape)[k]*w+np.broadcast_to(gx,m.shape)[k]);zv=zi[k].astype(np.float32);tv=t[k[0]]
                or_=np.lexsort((zv,pix));pix=pix[or_];zv=zv[or_];tv=tv[or_]
                pm=np.ones(len(pix),bool);pm[1:]=pix[1:]!=pix[:-1];pix=pix[pm];zv=zv[pm];tv=tv[pm]
                be=zv<Z[pix];Z[pix[be]]=zv[be];TRI[pix[be]]=tv[be]
    def ombrer(pix,t):
        yy,xx=np.divmod(pix,w);px=xx+0.5;py=yy+0.5
        X=ax[t];Y=ay[t];A=ar[t];A=np.where(np.abs(A)<1e-12,1e-12,A)
        b0=((X[:,1]-px)*(Y[:,2]-py)-(X[:,2]-px)*(Y[:,1]-py))/A;b1=((X[:,2]-px)*(Y[:,0]-py)-(X[:,0]-px)*(Y[:,2]-py))/A;b2=1-b0-b1
        b=np.stack([b0,b1,b2],1)/z[I[t]];b/=b.sum(1,keepdims=True)
        n=(N[I[t]]*b[:,:,None]).sum(1);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        uv=(U[I[t]]*b[:,:,None]).sum(1);pt=(P[I[t]]*b[:,:,None]).sum(1)
        col=np.ones((len(t),4),np.float32)*0.7;col[:,3]=1
        mi=Mi[t]
        for k,m in enumerate(nm):
            q=mi==k
            if not q.any(): continue
            if m in('TBM960_HUBLOTS',): col[q]=(0.10,0.22,0.42,0.62)
            elif m=='TBM960_PARE_BRISE': col[q]=(0.93,0.96,0.95,0.10)
            elif m in('TBM960_GLACE_FEUX',): col[q]=(0.95,0.96,0.97,0.14)
            elif m=='TBM960_GLACE_PHARE': col[q]=(0.12,0.12,0.13,0.15)
            elif m=='LIGHTS': col[q]=(1.0,0.97,0.85,1)
            elif m=='Registration_Number': col[q]=(1,0,1,0.25)
            else:
                b_=m.replace('TBM960_','').replace('HELICE_ROTATION','HELICE').replace('CONE_OMBRE','CONE')
                T=tex('TBM960_%s_ALBD.png'%b_,None if tt is None else min(tt,Image.open(dos+'TBM960_%s_ALBD.png'%b_).size[0]),dos)
                H,Wd=T.shape[:2];u=uv[q]%1.0
                xi=np.minimum((u[:,0]*Wd).astype(int),Wd-1);yi=np.minimum((u[:,1]*H).astype(int),H-1);col[q]=T[yi,xi]
                if m!='TBM960_TAMIS' and m!='TBM960_ETIQUETTES': col[q,3]=1
        return n,col,pt
    passe(ok&~vit[Mi])
    img=np.tile(np.array(fond,np.float32),(w*h,1))
    L=np.array(lum,float);L/=np.linalg.norm(L)
    def lumiere(n,col,pt):
        nl=n@L;v=c['o']-pt;v/=np.linalg.norm(v,axis=1,keepdims=True);hf=v+L;hf/=np.linalg.norm(hf,axis=1,keepdims=True)
        sp=np.clip((n*hf).sum(1),0,1)**60*0.25
        return np.clip(col[:,:3]*(amb*(0.75+0.25*n[:,1])+0.75*np.clip(nl,0,1))[:,None]+sp[:,None],0,1)
    pix=np.nonzero(TRI>=0)[0]
    if len(pix):
        n,col,pt=ombrer(pix,TRI[pix])
        if mode=='normal': img[pix]=n*0.5+0.5
        elif mode=='inv':
            v=c['o']-pt;img[pix]=np.where(((n*v).sum(1)<0)[:,None],np.array([1,0,0]),np.array([0.7,0.7,0.7])*np.clip(np.abs(n@L)*0.7+0.3,0,1)[:,None])
        elif mode=='id':
            rs=np.random.RandomState(3).rand(len(prims),3)*0.8+0.2;img[pix]=rs[Pi[TRI[pix]]]*np.clip(np.abs(n@L)*0.6+0.4,0,1)[:,None]
        else: img[pix]=lumiere(n,col,pt)
    TRIo=TRI.copy();Zo=Z.copy()
    if verre and mode=='tex' and (vit[Mi]&ok).any():
        # une couche de transparents, la plus proche, devant l'opaque (decalcomanies : petit decalage)
        dec=np.array([m in('TBM960_ETIQUETTES','Registration_Number') for m in nm])
        for famille,eps in ((dec,0.004),(vit&~dec,0.0)):
            Z[:]=Zo+eps;TRI[:]=-1
            passe(ok&famille[Mi])
            pix=np.nonzero(TRI>=0)[0]
            if len(pix):
                n,col,pt=ombrer(pix,TRI[pix]);a=col[:,3:4];img[pix]=img[pix]*(1-a)+lumiere(n,col,pt)*a
            if famille is dec: 
                pass
        Z[:]=Zo;TRI[:]=TRIo
    return img.reshape(h,w,3),TRIo.reshape(h,w),Zo.reshape(h,w),Pi
def sauver(img,f,ech=None):
    im=Image.fromarray((np.clip(img,0,1)**(1/1.0)*255).astype(np.uint8))
    if ech: im=im.resize((int(im.width*ech),int(im.height*ech)),Image.NEAREST if ech>1 else Image.LANCZOS)
    im.save(f)
