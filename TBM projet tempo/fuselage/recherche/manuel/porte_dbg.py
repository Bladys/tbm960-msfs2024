s=open('porte.py').read(); i=s.index('best=None'); exec(s[:i])
print('win extents',win.min(0),win.max(0)); print(win[:6],win[-4:])
p=np.array([69,np.radians(48),np.radians(32.8),0,0,0,6.055,.913])
q=proj(p,np.array([[5.785,Yc(.6,5.785),.6]]))[0]; p[4]=60.5-q[0]; p[5]=196.9-q[1]
for nm,P in (('win centre',(5.785,Yc(.6,5.785),.6)),('fwd top',(6.055,Yc(.913,6.055),.913)),('fwd mid',(6.055,Yc(.3,6.055),.3)),('fwd sill',(6.055,Yc(-.28,6.055),-.28)),('aft top',(7.135,Yc(.913,7.135),.913)),('aft mid',(7.135,Yc(.3,7.135),.3)),('aft sill',(7.135,Yc(-.28,7.135),-.28))):
    print(nm,P,proj(p,np.array([P]))[0].round(1))
R=res(p); n=np.cumsum([len(fwd),len(aft),len(top),len(win)])
for nm,a,b in zip(('fwd','aft','top','win'),np.r_[0,n[:-1]],n): print(nm,R[a:b].round(1)[:14])
