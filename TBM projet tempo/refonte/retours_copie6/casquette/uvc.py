import numpy as np; from PIL import Image, ImageDraw; import maille as M
z=np.load("pose.npz"); m=np.load("maille.npz"); n=int(len(m["G_F"])); T,U,F=z["T"][:n],z["U"][:n]*4096,z["F"][:n]; d=m["G_d"][m["G_F"]].min(1); A=m["G_A"][m["G_F"]].mean(1)
P=T*25.4; x=M.unit(P[:,1]-P[:,0]); nn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(nn,axis=1)/2; y=M.unit(np.cross(nn,x)); L=np.stack([np.stack([((P[:,i]-P[:,0])*w).sum(1) for w in (x,y)],-1) for i in (1,2)],-1)+np.eye(2)*1e-9; J=np.stack([U[:,1]-U[:,0],U[:,2]-U[:,0]],-1)@np.linalg.inv(L); s=np.linalg.svd(J,compute_uv=False); al=s[:,0]/s[:,1]; de=np.sqrt(s.prod(1))
def q(v,w,p): o=np.argsort(v); c=np.cumsum(w[o])/w.sum(); return [round(float(v[o][np.searchsorted(c,k)]),2) for k in p]
for nom,g in (("tout sauf repli",(F==0)&(d>4.5)),("bout (t>25) sauf repli",(F==0)&(d>4.5)&(A[:,0]>25))): print(nom,"aire cm2",round(ar[g].sum()/100),"densite 1 5 50 95 99 %",q(de[g],ar[g],(.01,.05,.5,.95,.99)),"allongement 50 90 95 99",q(al[g],ar[g],(.5,.9,.95,.99)))
b=(F==0)&(d>4.5)&(al>1.5); 
for t0 in range(-70,100,10):
    for j0 in range(0,60,10):
        g=b&(A[:,0]>=t0)&(A[:,0]<t0+10)&(A[:,1]>=j0)&(A[:,1]<j0+10)
        if ar[g].sum()>60: print("t",t0,"j",j0,"aire mm2",round(ar[g].sum()),"allong",round(float((al[g]*ar[g]).sum()/ar[g].sum()),2),T[g].mean((0,1)).round(1))
o=U.min((0,1)); im=Image.new("RGB",(1400,1260),"white"); D=ImageDraw.Draw(im); g0=F==0; o=U[g0].min((0,1)); [D.polygon([tuple((p-o)*1.45+10) for p in t],fill=(255,int(max(0,255-160*(a-1))),int(max(0,255-160*(a-1)))),outline=(120,120,120)) for t,a in zip(U[g0],al[g0])]; im.save("feuille.png")
