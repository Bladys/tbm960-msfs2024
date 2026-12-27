# ajoute la camera de l'image 6:50 a mes copies de cameras.json et vues.json
from projz import *
c = json.load(open(W + "/nez3/train_haut/cameras.json")); v = json.load(open(W + "/nez3/train_haut/vues.json"))
c["z1"] = dict(f=float(Fz) / 1.5, c=[640., 360.], R=Rz.tolist(), t=(-Rz @ Cz).tolist(), braquage=0., compression=0.)
v["z1ljcq"] = dict(photo="z1", x0=500, y0=0, w=500, fichier="photos/z1ljcq.jpg"); v["z1large"] = dict(photo="z1", x0=300, y0=-60, w=980, fichier="photos/z1ljcq.jpg")
json.dump(c, open(W + "/nez3/train_haut/cameras.json", "w")); json.dump(v, open(W + "/nez3/train_haut/vues.json", "w")); print("ok")
