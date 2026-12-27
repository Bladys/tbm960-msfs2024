"""Ecrit greffons/src/25_avion.js : contours de notre avion vu de dessus, en metres (x vers la gauche de l'avion, z vers l'avant)."""
import sys, os, numpy as np, json
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/outils')
import silhouette as S
from PIL import Image, ImageDraw
E=200.0; X0,Z0=-7.0,-11.0; W,H=int(14*E),int(12*E)
def masque(tris):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for v,i in tris:
        q=np.c_[(v[:,0]-X0)*E,(v[:,2]-Z0)*E]
        for t in i:
            d.polygon([tuple(q[t[0]]),tuple(q[t[1]]),tuple(q[t[2]])],fill=255,outline=255)
    return np.asarray(im)>0
def rdp(P,tol):
    P=np.asarray(P,float)
    if len(P)<3: return P
    a,b=P[0],P[-1]; n=b-a; L=np.hypot(*n) or 1e-9; d=np.abs(n[0]*(P[:,1]-a[1])-n[1]*(P[:,0]-a[0]))/L; k=int(d.argmax())
    if d[k]<tol: return np.array([a,b])
    return np.r_[rdp(P[:k+1],tol)[:-1],rdp(P[k:],tol)]
fus=S.lit('TBM960_FUSELAGE_LOD0.gltf' if '0' in sys.argv else 'TBM960_FUSELAGE_LOD2.gltf'); cap=S.lit('TBM960_CAPOT_LOD2.gltf'); cone=[x for x in S.lit('TBM960_HELICE_LOD2.gltf') if x[0]=='CONE_HELICE']
ail=S.lit('TBM960_AILE_GAUCHE_LOD2.gltf')
corps=masque([(v,i) for n,v,i in fus if n.startswith('FUSELAGE') or n.startswith('PORTE')]+[(v,i) for n,v,i in cap+cone])
# demi-largeur du corps, rangee par rangee, en partant de l'axe (l'empennage horizontal deborde : on l'ote plus bas)
xs=(np.arange(W)+.5)/E+X0; zs=(np.arange(H)+.5)/E+Z0
R=[]
for r in range(H):
    c=np.where(corps[r])[0]
    if len(c): R.append((zs[r],xs[c].max(),-xs[c].min()))
R=np.array(R); print('corps z',R[0,0],R[-1,0],'largeur max',R[:,1].max())
q=R[(R[:,0]>-9.0)]; g=rdp(np.c_[q[:,1],q[:,0]],.012)
bout=R[(R[:,0]>-9.0)&(R[:,0]<-8.9)][:,1].mean(); print('demi-largeur a z=-9 :',bout)
# derriere -9 m : l'empennage cache le corps vu de dessus ; largeur lue sur les pieces sous le plan horizontal
bas=[]
for z in np.arange(-10.2,-9.0,.1):
    w=0
    for n,v,i in fus:
        if n=='FUSELAGE_MESH':
            m=(np.abs(v[:,2]-z)<.06)&(v[:,1]<.45)&(np.abs(v[:,0])<.5)
            if m.any(): w=max(w,v[m,0].max())
    bas.append((w,z))
print('sous l empennage',[(round(float(a),3),round(float(b),2)) for a,b in bas])
aile=masque([(v,i) for n,v,i in ail if not n.startswith('VIS')]); L=[]
for c in range(int((.76-X0)*E),W):
    r=np.where(aile[:,c])[0]
    if len(r): L.append((xs[c],zs[r].max(),zs[r].min()))
L=np.array(L); ba=rdp(L[:,[0,1]],.012); bf=rdp(L[:,[0,2]],.012); print('aile',len(ba),len(bf))
emp=masque([(v,i) for n,v,i in fus if n in('FUSELAGE_MESH','QUEUE_PROFONDEUR_G_MESH')]); L2=[]
for c in range(int((.45-X0)*E),int((2.6-X0)*E)):
    r=np.where(emp[:int((-8.8-Z0)*E),c])[0]
    if len(r): L2.append((xs[c],zs[r].max(),zs[r].min()))
L2=np.array(L2); ea=rdp(L2[:,[0,1]],.012); ef=rdp(L2[:,[0,2]],.012); print('empennage',ea.round(2).tolist(),ef.round(2).tolist())
def b(n):
    v=np.concatenate([x[1][np.unique(x[2])] for x in fus if x[0]==n]); return [float(v[:,0].min()),float(v[:,0].max()),float(v[:,2].min()),float(v[:,2].max())]
po={k:[round(t,3) for t in b(n)] for k,n in (('cabine','PORTE_CABINE_MESH'),('pilote','PORTE_PILOTE_MESH'),('soute','PORTE_SOUTE_MESH'),('issue','ISSUE_MESH'))}; print(po)
der=np.concatenate([x[1][np.unique(x[2])] for x in fus if x[0] in('QUEUE_DIRECTION_MESH',)]); print('gouverne z',der[:,2].min(),der[:,2].max())
out={'corps':np.r_[g[::-1],[]].round(3).tolist() if False else g[::-1].round(3).tolist(),'aileA':ba.round(3).tolist(),'aileF':bf.round(3).tolist(),'empA':ea.round(3).tolist(),'empF':ef.round(3).tolist(),'portes':po}
print({k:len(v) for k,v in out.items()})
json.dump(out,open('H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/essai/mesures/silhouette.json','w'))
