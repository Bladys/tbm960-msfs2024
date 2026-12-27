import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
import mouv_fus_porte_pilote as MV; av={k:tuple(round(float(x),3) for x in v["origine"]) for k,v in MV.GROUPES.items() if "PENE" in k or "CORDON_BAS" in k}; import pieces6_mecanisme as Z
f=lambda t:tuple(round(float(x),4) for x in t)
print("PENES = {"); [print('    "%s": dict(%s),'%(k,", ".join("%s=%s"%(a,f(b) if isinstance(b,tuple) else round(b,4)) for a,b in v.items()))) for k,v in Z.PENES6.items()]; print("}\nTIGE = (np.array(%s), np.array(%s))"%tuple(str(list(f(t))) for t in Z.TIGE6))
print("# origines des pivots, avant -> apres :"); [print("#",k,av[k],"->",f(MV.GROUPES[k]["origine"])) for k in av]
