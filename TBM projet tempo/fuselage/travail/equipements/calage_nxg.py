"""N14NX vu de gauche (5184 x 3888) : camera calee par le module empennage (cam14.npy, lue seulement) -> cam_nxg.json au format de mesure.py"""
import json, numpy as np
from scipy.spatial.transform import Rotation as Rot
V = np.load("../empennage/cam14.npy"); print(V); json.dump(dict(f=float(np.exp(V[0]) * 1000), R=Rot.from_rotvec(V[1:4]).as_matrix().tolist(), pos=V[4:7].tolist(), k1=float(V[7]), w=5184, h=3888), open("cam_nxg.json", "w"))
