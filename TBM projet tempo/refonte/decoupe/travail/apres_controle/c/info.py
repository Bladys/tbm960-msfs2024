from com import *
import collections
for lab, gs in [("ref", [lod("FUSELAGE",0,REF)]), ("new", [lod(m,0,PK+"/attachments/Rays/TBM960_%s/model"%m.capitalize()) for m in MODS])]:
    for g in gs:
        print(lab, os.path.basename(g.path), "skins", len(g.d.get("skins",[])), "ext", g.d.get("extensionsUsed"))
        for m in g.d["materials"]:
            if m.get("alphaMode") or m.get("doubleSided"): print("   mat", m["name"], m.get("alphaMode"), m.get("doubleSided"), list(m.get("extensions",{}))[:5])
        # accord enroulement / normales
        agree=tot=0; lo=np.full(3,1e9); hi=-lo
        for i in range(len(g.nodes)):
            W = world(g,i)
            for p in g.prims(i):
                T = g.tri(p)
                if not len(T): continue
                P = g.acc(p["attributes"]["POSITION"])[:, :3].astype(float); Nn = g.acc(p["attributes"]["NORMAL"])[:, :3].astype(float)
                F = P[T]; n = np.cross(F[:,1]-F[:,0], F[:,2]-F[:,0]); s = (n*Nn[T].sum(1)).sum(1); agree += (s>0).sum(); tot += len(s)
                Q = F.reshape(-1,3)@W[:3,:3].T+W[:3,3]; lo=np.minimum(lo,Q.min(0)); hi=np.maximum(hi,Q.max(0))
        print("   enroulement d'accord avec les normales: %d / %d ; boite" % (agree, tot), lo.round(3), hi.round(3))
