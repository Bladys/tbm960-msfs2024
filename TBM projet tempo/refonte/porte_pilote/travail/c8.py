exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
p=bord_levre(); V=np.array(p.v).reshape(-1,3); print(len(V),V[:27].round(2).tolist()); A=np.array(json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/sortie/bord_porte.json"))["arete"])
d=np.sqrt(((V[:,None]-A)**2).sum(2)).min(1).reshape(-1,9) if len(V)%9==0 else None; print((d[:,3:6]*25.4).round(1).tolist() if d is not None else "nb")
