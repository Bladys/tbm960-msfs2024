import sys,numpy as np; sys.path[:0]=['outils','../socle']; import croquis as C, vues, lieux, gltf_ecrit, morceaux as MO, porte
d=gltf_ecrit.Doc(C.MOD+'TBM960_FUSELAGE_LOD0.gltf'); _,_,t,q=porte.courbe(d,'PORTE_PILOTE'); p0=MO.positions(d)['PORTE_PILOTE']; N={n['name']:n for n in d.j['nodes']}; S=set(); pile=['PORTE_PILOTE']
while pile:
    n=N[pile.pop()]; S.add(n['name']); pile+=[d.j['nodes'][c]['name'] for c in n.get('children',[])]
k=np.argmax([np.degrees(2*np.arccos(min(1,abs(v[3])))) for v in q]); x,y,z,w=q[k]; R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
print('angle',np.degrees(2*np.arccos(abs(w))).round(1),'noeuds de la porte',len(S))
L=[]
for e in C.charge(['FUSELAGE','COCKPIT','TABLETTE'],set()):
    e=list(e)
    if e[0] in S or e[0].startswith('GAU_034'): e[2]=(e[2]-p0)@R.T+p0
    L.append(tuple(e))
P=np.vstack([e[2].reshape(-1,3) for e in L if e[0]=='PORTE_PILOTE_MESH']); print('porte ouverte',P.min(0).round(0),P.max(0).round(0)); o=np.array(vues.OEIL,float); v=(P.min(0)+P.max(0))/2
Q,Z,_=C.tire(L,o,v,.6,300,200,None)
for i,n in sorted(zip(*np.unique(Q,return_counts=True)),key=lambda e:-e[1])[:8]: print(L[i][0] if i>=0 else 'CIEL',round(100*n/60000,1),'%')
C.tire(L,o,v,.6,900,600,'bis_porte_ouverte.jpg')
