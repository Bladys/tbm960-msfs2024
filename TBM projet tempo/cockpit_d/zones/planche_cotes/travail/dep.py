import sys, numpy as np, importlib.util
_a=sys.argv; sys.argv=['apercu.py']; sys.path.insert(0,'../src'); sys.dont_write_bytecode=True
import apercu
s=importlib.util.spec_from_file_location("fam_x",_a[1]+"/familles.py"); F=importlib.util.module_from_spec(s); s.loader.exec_module(F)
np.savez(_a[2], frein=np.array(F.frein().bas["FIXE"].v,float), statique=np.array(F.statique().bas["FIXE"].v,float))
