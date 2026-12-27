import pickle,numpy as np
V=pickle.load(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_porte/voisins.pkl","rb"))
for a in V:
    if "TAB" in str(a[1]) or "TAB" in str(a[2]): print([type(x).__name__ for x in a],a[0],a[1],a[2],a[3] if isinstance(a[3],str) else "",[getattr(x,"shape",None) for x in a], a[4].min(0),a[4].max(0))
