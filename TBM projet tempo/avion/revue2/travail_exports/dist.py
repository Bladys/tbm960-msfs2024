import sys
from scene import *
# couples autour des changements du fuselage, ecran 2160 lignes, sur-echantillonnage 3
which=sys.argv[1]
POSE={k:0.0 for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE')};POSE.update(TRAIN_AVANT=0.84,TRAIN_AVANT_DIRECTION=0.5)
dirs={'g':(0.75,0.2,0.6),'d':(-0.8,0.25,-0.5),'b':(0.35,-0.8,0.3)}
fr=1/(2*np.tan(np.radians(45)/2))
fus_t={'32':14.4,'43':5.4,'21':58.7}[which]
la,lb={'32':(2,3),'43':(3,4),'21':(1,2)}[which]
ctr,D=SPH['FUSELAGE'];dist=100*D*fr/fus_t
HE=2160;ligne=[]
for nm,dv in dirs.items():
    dv=np.array(dv)/np.linalg.norm(dv);e=ctr+dist*dv
    ims=[]
    for lf in (la,lb):
        pr=[]
        for m in ('HELICE','CAPOT','TRAIN'):
            l,t=niveau(m,e,fr);pr+=G(m,l).prims(POSE,lambda n:not n.startswith(('PROP_ROTATION','ROUE_FLOUE','CONE_OMBRE')))
            if lf==la: print(which,nm,m,l,round(t,1))
        pr+=G('FUSELAGE',lf).prims(POSE,lambda n:not n.startswith(('GPU_CABLE','IMMAT')))
        hp=HE*fus_t/100*1.02;ss=3 if which!='21' else 2;w=h=int(hp*ss)
        c=cam(e,ctr,2*np.degrees(np.arctan((fus_t/100*1.02/2)/fr)),w,h,(0,1,0))
        im,tr,z,pi=rendre(pr,c,tt=1024);cov=(tr>=0).reshape(h,w)
        im=im[:h//ss*ss,:w//ss*ss].reshape(h//ss,ss,w//ss,ss,3).mean((1,3));cv=cov[:h//ss*ss,:w//ss*ss].reshape(h//ss,ss,w//ss,ss).mean((1,3));ims.append((im,cv))
    a,b=ims;dif=np.abs(a[0]-b[0]).max(2);un=np.maximum(a[1],b[1])>0.5
    print('%s %s dist %.0f m : ecart couleur moyen dans la silhouette %.3f ; pixels > 0,25 : %.1f %% ; silhouette changee : %.1f %%'%(which,nm,dist,dif[un].mean(),100*(dif[un]>0.25).mean(),100*np.abs(a[1]-b[1]).sum()/un.sum()))
    H=a[0].shape[0];y=slice(int(H*0.25),int(H*0.75)) if nm!='b' else slice(int(H*0.1),int(H*0.9))
    ligne.append(np.concatenate([a[0],b[0],np.repeat(dif[:,:,None],3,2)],1))
im=np.concatenate(ligne,0);sauver(im,'img/dist_%s.png'%which,{'32':2,'43':4,'21':1}[which])
