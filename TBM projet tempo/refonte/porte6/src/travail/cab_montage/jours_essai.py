# jours_essai.py <avant|apres> <k/n> : jours.py INCHANGE, sur la scene d'essai
import sys, os, runpy
T_="H:/TBM 980/TBM 960/TBM projet tempo/"
os.environ["ESSAI"]=sys.argv[1]; k=sys.argv[2]
E="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail/cab_montage/"; sys.path.insert(0,E); sys.dont_write_bytecode=True
import montage
os.makedirs(E+"jours",exist_ok=True)
sys.argv=["jours.py",montage.PR,E+"jours/"+os.environ["ESSAI"],k]
runpy.run_path(T_+"refonte/porte6/jours.py",run_name="__main__")
