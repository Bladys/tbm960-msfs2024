from mes import *
X=3.54; S=np.linspace(34.8,69,60); y=np.array([PC.pt(s,PC.abscisse(s,x=X),1,0)[1] for s in S]); k=np.polyfit(S,y,1); r=y-np.polyval(k,S); print('pente',k,'ecart min/max',r.min(),r.max())
for a in (.13,.15,.16,.18):
    print(a,'profondeur a 32.6: %.3f'%(PC.pt(32.6,PC.abscisse(32.6,x=X),1,0)[1]-np.polyval(k,32.6)+a),'a 69: %.3f'%(PC.pt(69.,PC.abscisse(69.,x=X),1,0)[1]-np.polyval(k,69.)+a),'min %.3f max %.3f'%(r.min()+a,r.max()+a))
print([ (round(s,1),round(float(q),3)) for s,q in zip(S[::6],r[::6])])
