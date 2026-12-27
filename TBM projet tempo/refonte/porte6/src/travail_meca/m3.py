import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; import numpy as np, peau as K
z=np.load(T+"refonte/porte6/src/travail_meca/voisins.npz")
c=K.C("porte_pilote")
# etapes : voisins fixes qui restent, dans la baie ; distance signee a C et profondeur sous S
for k in z.files:
    n,o,m=k.split("|")
    if m in("porte_pilote",) and not n.startswith("PP_PEAU"): continue
    if n.startswith("PEAU_AV_V") or n.startswith("KARMAN") : continue
    V=np.unique(z[k].reshape(-1,3),axis=0); V=V[(V[:,0]>15)&(V[:,2]<-112)&(V[:,2]>-150)&(V[:,1]>-13)]
    if not len(V): continue
    q,e=K.vers_carte(V); d=K.epaisseur(q); l,t=c.proche(q); g=(e<0)&(-e<d-4)&(np.abs(t)<40)
    if g.sum()>3: print("%-26s %-13s n%5d  h %.0f..%.0f  t %.0f..%.0f  l %.0f..%.0f"%(n,o,g.sum(),(-e[g]).min(),(-e[g]).max(),t[g].min(),t[g].max(),l[g].min(),l[g].max()))
