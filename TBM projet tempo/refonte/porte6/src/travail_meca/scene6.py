"""bl scene6.py : range l'avion d'essai du jour (autour de la porte) dans scene6.npz, pour sections6.py ($PY)"""
import sys; sys.dont_write_bytecode=True
src=open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_meca/joint6.py",encoding="utf8").read().split("c=K.C(")[0]; exec(src); np.savez_compressed("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_meca/scene6.npz",P=P,M=M,n=np.array([m["noeud"] for m in meta]))
