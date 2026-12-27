# lanceur : bl run.py <script> args  ou  $PY run.py <script> args ; charge d'abord les modules de v5/src (V5SRC pour un autre dossier), puis le script tel quel
import sys,os; V5=os.path.dirname(os.path.abspath(__file__)).replace("\\","/")+"/"; sys.dont_write_bytecode=True; _s=V5.split("travail_prise")[0]; sys.path[:0]=[os.environ.get("V5SRC",V5+"src"),_s,_s+"../../avion/src/fuselage"]
import pieces6_prise,pieces6_porte
_i=sys.argv.index("--")+1 if "--" in sys.argv else 1; _f=sys.argv[_i]; sys.argv=[_f,"--",*sys.argv[_i+1:]] if "--" in sys.argv else [_f,*sys.argv[_i+1:]]
print("(modules : %s)"%os.path.dirname(pieces6_prise.__file__)); __file__=_f; exec(compile(open(_f,encoding="utf-8").read(),_f,"exec"),globals())
