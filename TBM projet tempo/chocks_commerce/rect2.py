import sys, numpy as np, json
sys.argv=[sys.argv[0],sys.argv[1],sys.argv[2]]
exec(open(sys.argv[1]+'/rect.py').read().split('L=300*mm')[0])
O=sys.argv[2]; L=300*mm; yG=-51.69-60/25.4
S=json.load(open(O+'/section/section_cale_type_geneve_167x152.json')); T=json.load(open(O+'/section/section_cale_moulee_155x130.json'))
from PIL import ImageDraw
W=[]
for ph,dpx in (('fhahf554',(-0.6,2.2)),('fhahf651',(0.0,-0.3))):
    s,X,o=face(ph,80.35-L,80.35,-148.65,yG,-.9,1,dpx,s0=-100,s1=100,ds=.25); lum=o@[.299,.587,.114]; col=o[:,:,0]-o[:,:,2]
    # line of the strip centre : centroid of the red-blue difference in each column, straight line fitted
    m=np.abs(s)<25; cc=[];ii=range(20,240,5)
    for i in ii:
        w=np.clip(col[m,i-2:i+3].mean(1)-8,0,None); cc.append((w*s[m]).sum()/max(w.sum(),1e-6))
    a,b=np.polyfit(list(ii),cc,1); print(ph,'strip centre line s = %.2f + %.4f per mm of block (rms %.2f)'%(b,a,np.std(np.array(cc)-np.polyval([a,b],list(ii)))))
    # straightened profile : columns 30..230
    prof=[]; 
    for i in range(30,231): prof.append(np.interp(np.arange(-85,86,.25),s-(a*i+b),lum[:,i]))
    g=np.arange(-85,86,.25); p=np.mean(prof,0); q=p-gaussian_filter1d(p,40)
    hp=(np.max(p[np.abs(g)<14])+np.median(p[(np.abs(g)>14)&(np.abs(g)<24)]))/2; k=np.where((p>hp)&(np.abs(g)<18))[0]; print('   strip width at half height',g[k[-1]]-g[k[0]],'from',g[k[0]],'to',g[k[-1]],'level',p[np.abs(g)<5].mean().round(1),'rubber',np.median(p[np.abs(g)>20]).round(1))
    pk=[(round(float(g[i]),1),round(float(q[i]),2)) for i in range(8,len(g)-8) if q[i]==q[i-8:i+9].max() and abs(g[i])>11]; vl=[(round(float(g[i]),1),round(float(q[i]),2)) for i in range(8,len(g)-8) if q[i]==q[i-8:i+9].min() and abs(g[i])>8]
    print('   crests',pk); print('   valleys',vl)
    W.append((ph,g,p,q))
def crests(pol,n0,c0):
    """positions along the right slope of the local maxima of the distance to the chord ; n0 angle of the normal, c0 centre"""
    p=np.array(pol)-c0; a=np.radians(n0); n=np.array([np.cos(a),np.sin(a)]); t=np.array([-n[1],n[0]]); u=p@t; h=p@n; k=h>h.max()-22; return u[k],h[k]
H=[]
u,h=crests(S['outline'],30,np.array([0,S['hole']['z']])); H.append(('Vulcascot type 167x152',u,h))
r=np.array([35.6,85.6])-np.array([51.2,57.6]); r/=np.hypot(*r); nn=np.degrees(np.arctan2(-r[0],r[1])); c=(np.array([35.6,85.6])+np.array([51.2,57.6]))/2; u,h=crests(T['outline'],nn,c); H.append(('Tarmac type 155x130',u,h))
I=Image.new('RGB',(1720,1100),'white'); d=ImageDraw.Draw(I); fx=lambda v:860+v*9.6
for y0,(ph,g,p,q) in zip((250,560),W):
    d.line([(fx(a),y0-b*5) for a,b in zip(g,np.clip(q,-25,30))],fill='black',width=2); d.text((10,y0-150),ph+' luminance along the slope, apex to the right',fill='black')
for y0,(nm,u,h) in zip((800,1000),H):
    i=np.argsort(u); u,h=u[i],h[i]; d.line([(fx(a),y0-b*8) for a,b in zip(u,h-h.max()+8)],fill='blue',width=2); d.text((10,y0-90),nm,fill='blue')
for v in range(-80,81,10): d.line([(fx(v),0),(fx(v),1100)],fill=(225,225,225)); d.text((fx(v)+2,2),str(v),fill='red')
I.save(sys.argv[1]+'/prof.png')
