# exporter_fus.py avec le mouvement de porte du pilote qui va avec le fichier maitre du 25/12 01:32 (l'equipe de la porte a change la source a 12:36, le maitre n'est pas encore refait)
import sys, runpy, importlib.util
sys.dont_write_bytecode = True
R = "H:/TBM 980/TBM 960/TBM projet tempo/refonte"; SF = R + "/avion/src/fuselage"; sys.path.insert(0, SF); sys.path.append(R + "/avion/src")
s = importlib.util.spec_from_file_location("mouv_fus_porte_pilote", R + "/porte_pilote/avant/mouv_fus_porte_pilote.py"); m = importlib.util.module_from_spec(s); sys.modules[s.name] = m; s.loader.exec_module(m)
runpy.run_path(SF + "/exporter_fus.py", run_name="__main__")
