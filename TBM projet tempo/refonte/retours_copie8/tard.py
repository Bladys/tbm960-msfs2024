import sys,os
os.chdir("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/comportements"); sys.path[:0]=[".","outils"]; sys.dont_write_bytecode=True
import essais as Es, essais_systemes as Y, memoire_poste as M
v=Es.vol(memoire={}); v.attend(8.); Y.vers(v,"BARRE_SECOURS","NORMAL"); Y.prepare(v); Y.vers(v,"PHARES","TAXI") if "PHARES" in v.C else None; v.attend(62.)
g={k:v.V.get("L:TBM960_"+k,0.) for k,_ in M.GARDEES}; lu=lambda v:{k:v.V.get("L:TBM960_"+k,0.) for k in list(M.ENUMS)+M.SUITES}; a=lu(v)
for t in (7.5,7.7,7.8,7.9,8.,8.1,8.2,30.):
    w=Es.vol(memoire={}); w.attend(t)if t else None
    w.V.update({"L:TBM960_"+k:x for k,x in g.items()}); w.attend(12.); b=lu(w); d={k:(a[k],b[k]) for k in a if abs(a[k]-b[k])>1e-6}; print("relue a",t,"s : ", "retrouve" if not d else "PERDU %d %s"%(len(d),list(d.items())[:4]))
