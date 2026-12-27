# -*- coding: utf-8 -*-
"""photo / modele, meme camera, autour de la decoupe du cone de chaque pale. python decoupe_cmp.py photo pale demi ech sortie [gamma_p gamma_m]"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/helice")
from cote import *
def vue(k,num,demi,ech,R=9.6,a=0.0,gp=1.0,gm=1.0,n=3000):
    C=cam_hel(k); az,el,r,d=reglage(C["pos"],(0,0,0),n,n); V=vcam(az,el,r,(0,0,0),n,n); th=np.radians(POSE[k][0]+72*num)
    q=vproj(V,[[R*np.cos(th),R*np.sin(th),a]])[0]; q2=vproj(V,[[(R+1)*np.cos(th),(R+1)*np.sin(th),a]])[0]
    pin=n/2/np.tan(CH/2)/np.linalg.norm(V["o"]-np.array([R*np.cos(th),R*np.sin(th),a])); h=demi*pin; b=(int(q[0]-h),int(q[1]-h),int(q[0]+h),int(q[1]+h))
    im=cote(k,'hel',b,ech); A=np.asarray(im).astype(float)/255; w=(im.width-10)//2
    for (x0,x1,g) in ((0,w,gp),(w+10,im.width,gm)):
        s=A[:,x0:x1]; lo,hi=np.percentile(s,.5),np.percentile(s,99.5); A[:,x0:x1]=((s-lo)/(hi-lo)).clip(0,1)**(1/g)
    return Image.fromarray((A*255).astype(np.uint8)),pin*ech
if __name__=="__main__":
    k,num,demi,ech,out=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]; gp=float(sys.argv[6]) if len(sys.argv)>6 else 1.6; gm=float(sys.argv[7]) if len(sys.argv)>7 else 1.6
    im,p=vue(k,num,demi,ech,gp=gp,gm=gm); im.save(out); print(im.size,"px/in",round(p,1))
