# verifier_export_fus.py avec le mouvement de porte du pilote qui etait en place au depart de l'export (l'equipe de la porte l'a change a 12:36, pendant l'export)
import sys, runpy, importlib.util
sys.dont_write_bytecode = True
R = "H:/TBM 980/TBM 960/TBM projet tempo/refonte"; SF = R + "/avion/src/fuselage"; sys.path.insert(0, SF); sys.path.append(R + "/avion/src")
s = importlib.util.spec_from_file_location("mouv_fus_porte_pilote", R + "/porte_pilote/avant/mouv_fus_porte_pilote.py"); m = importlib.util.module_from_spec(s); sys.modules[s.name] = m; s.loader.exec_module(m)
sys.argv = [SF + "/verifier_export_fus.py", R + "/avion/projet/model"]; runpy.run_path(sys.argv[0], run_name="__main__")
