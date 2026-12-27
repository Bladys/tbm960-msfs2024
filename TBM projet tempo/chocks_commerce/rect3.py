# right wheel of F-HAHF, forward block (smaller type) : unfold its forward slope ; free search of the slope offset is replaced by the strip line itself
import sys, numpy as np
exec(open(sys.argv[1]+'/rect.py').read().split('L=300*mm')[0])
L=300*mm; yD=-49.70-60/25.4; rows=[]
def face2(ph,x0,x1,ac,yg,lac,sgn,flat,zc,ang,s0=-90,s1=90,ds=.25,nx=301):
    s=np.arange(s0,s1,ds); X=np.linspace(x0,x1,nx); a=np.radians(ang); G,Sg=np.meshgrid(X,s); A=ac+np.tan(np.radians(lac))*(G-x1)
    u=sgn*(np.cos(a)*flat-np.sin(a)*Sg); z=zc+np.sin(a)*flat+np.cos(a)*Sg
    P=proj(ph,np.c_[G.ravel(),(yg+z*mm).ravel(),(A+u*mm).ravel()])-0.5
    o=np.stack([map_coordinates(IM[ph][:,:,c],[P[:,1],P[:,0]],order=3).reshape(G.shape) for c in range(3)],-1); return s,X,o
for ph in ('fhahf554','fhahf651'):
    s,X,o=face2(ph,-70.47-L,-70.47,-151.45,yD,1.5,1,48.,54.,27.5); lum=o@[.299,.587,.114]; col=o[:,:,0]-o[:,:,2]
    m=np.abs(s)<30; cc=[]; ii=list(range(30,260,6))
    for i in ii: w=np.clip(col[m,i-3:i+4].mean(1)-8,0,None); cc.append((w*s[m]).sum()/max(w.sum(),1e-6))
    a,b=np.polyfit(ii,cc,1); print(ph,'strip line %.2f %+.4f/mm rms %.2f'%(b,a,np.std(np.array(cc)-np.polyval([a,b],ii))))
    g=np.arange(-80,80,.25); prof=np.mean([np.interp(g,s-(a*i+b),lum[:,i]) for i in range(40,250)],0); q=prof-gaussian_filter1d(prof,40)
    dk=np.median(prof[(np.abs(g)>14)&(np.abs(g)<24)]); hp=(prof[np.abs(g)<12].max()+dk)/2; k=np.where((prof>hp)&(np.abs(g)<20))[0]; print('  width',g[k[-1]]-g[k[0]],g[k[0]],g[k[-1]],'level',prof[np.abs(g)<4].mean().round(1),'dark',dk.round(1))
    print('  crests',[(round(float(g[i]),1),round(float(q[i]),1)) for i in range(8,len(g)-8) if q[i]==q[i-8:i+9].max() and abs(g[i])>12])
    im=np.clip(255*(np.clip(o,0,255)/255)**.55,0,255).astype(np.uint8)[::-1]; rows.append(Image.fromarray(im).resize((1500,900),Image.BICUBIC))
w=Image.new('RGB',(1500,1808),'red'); w.paste(rows[0],(0,0)); w.paste(rows[1],(0,908)); w.save(D+'/rect3.png')
