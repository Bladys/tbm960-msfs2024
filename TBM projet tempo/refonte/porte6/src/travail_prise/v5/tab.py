# languettes de TAB_SUPPORT contre le joint et l'ebrasement neufs : ce qui depasse, et de combien monter la tablette
import sys,numpy as np, pieces6_porte as M, pieces6_prise as PR, peau as K; from scipy.spatial import cKDTree; IN=25.4
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_3/gl.py",encoding="utf-8").read())
S=np.concatenate([t for n,m,t in Doc("TBM960_TABLETTE_LOD0.gltf").mailles({"TAB_PORTE":0,"TAB_CORPS":1.0,"TAB_GRIFFES":1.0}) if n=="TAB_SUPPORT"]); v=K.verre("vitre_porte"); h=float(sys.argv[1]) if len(sys.argv)>1 else 2.9
nx=26; f=np.linspace(0,1,nx+1); a,b=np.meshgrid(f,f); g=a+b<=1.001; w=np.stack([1-a[g]-b[g],a[g],b[g]],1); H=np.array([-.130,.9915,-.002])
for up in (0,.5,1,1.5,2):
    q,p=K.vers_carte(S.reshape(-1,3)+H*up/IN,"X"); l,d=v.proche(q); L=np.stack([l,d,p],1).reshape(-1,3,3); r=[]
    for c in (1355.,1446.):
        k=(np.abs(L[:,:,0]-c).min(1)<14)&(L[:,:,1].max(1)>-9)&(L[:,:,2].min(1)<20)&(L[:,:,2].max(1)>8); Q=(L[k].transpose(0,2,1)@w.T).transpose(0,2,1).reshape(-1,3); Q=Q[(abs(Q[:,0]-c)<14)&(Q[:,1]>-6.6)]
        # joint : profondeur p du cordon a la distance d ; la face cabine de la languette = le plus grand p pour (l, d)
        fz=np.array([0,.2,.5,.82,1.]); z=12.; pj=np.r_[z+.1,[9.2+(z-9.2)*(1-u)+h*np.sin(np.pi*min(1,.08+.92*u))**.75 for u in fz]]; dj=np.r_[1.4,-6.6*fz]; o=np.argsort(dj)
        i=np.round((Q[:,0]-c+14)/1.).astype(int)*100+np.round((Q[:,1]+7)/.5).astype(int); top={}
        for ii,pp,dd in zip(i,Q[:,2],Q[:,1]): top[ii]=max(top.get(ii,(-9,0)),(pp,dd))
        T=np.array(list(top.values())); e=np.interp(T[:,1],dj[o],pj[o])-T[:,0]; bout=Q[:,1].max(); r.append("l %d : bout a %+.2f mm du bord de la glace, prof %.1f-%.1f, cordon au-dessus de la languette : max %.2f mm sur %d %% de sa surface"%(c,bout,Q[Q[:,1]>bout-.5][:,2].min(),Q[Q[:,1]>bout-.5][:,2].max(),e.max(),100*(e>.02).mean()))
    print("monte de %.1f mm |"%up," | ".join(r))
m=PR.ebrasement(); q,p=K.vers_carte(m.V,"X"); l,d=v.proche(q)
for c in (1355.,1446.): g=(abs(l-c)<20)&(p<22)&(p>11); o=np.argsort(p[g]); print("ebrasement l %d (prof, distance au bord de la glace) :"%c,sorted({(round(float(x)),round(float(y),1)) for x,y in zip(p[g][o],d[g][o])}))
