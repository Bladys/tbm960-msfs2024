from m_global import *
def ligne_(nom,fixe):
    c,z,r=cale(fixe); print("%-34s cout %.1f | "%(nom,c)+" ".join("%s=%.2f"%t for t in zip(NOM,z))+" || "+" ".join("%s %.1f"%(k.replace("arete","ar").replace("crete","cr"),np.sqrt(np.sum(v**2))) for k,v in r.items()),flush=True)
if __name__=="__main__":
  for v in (.55,.62,.66,.70,.75,.80,.85): ligne_("vp=%.2f, vc=vp, arete libre"%v,dict(vp=v,vc=v))
if __name__=="__main__":
  for v in (.62,.66,.70,.75,.80): ligne_("vp=%.2f, vc libre, arete libre"%v,dict(vp=v))
if __name__=="__main__":
  for v in (.66,.70,.75): ligne_("vp=%.2f, vc=vp, sx=0"%v,dict(vp=v,vc=v,sx=0))
