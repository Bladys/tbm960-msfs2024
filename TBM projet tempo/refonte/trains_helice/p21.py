from pbr import *
from PIL import Image
A = "H:/TBM 980/TBM 960/TBM projet tempo/train/aopa/"
for f in ("03_i03yh3.jpg", "06_qu84w6.jpg", "07_qvp61u.jpg", "09_70ynwe.jpg", "10_abylut.jpg", "14_ldu591.jpg"): print(f, Image.open(A + f).size)
cote(MOI + "p11_phare.png", A + "06_qu84w6.jpg", MOI + "cmp_phare.jpg", 760, ("NOUS (verre non dessine par mon outil)", "Vrai TBM 960 de 2024 (photo AOPA de face)"))
S = charge_pbr(["TRAIN", "CAPOT", "FUSELAGE"]); S = [s for s in S if s["noeud"] != "ROUE_FLOUE"]
im, Q, mc, ma, F = rp(S, regarde((.0, -.98, .05), (.0, -.96, -1.2), .34), 900, 1100, MOI + "p21_avant_face.png", soleil=(.4, .8, .7), ombre=False); moyennes(Q, mc, ma, F, .006)
im, Q, mc, ma, F = rp(S, regarde((-.02, -.86, -.55), (.0, -.80, -1.2), .24), 1200, 950, MOI + "p21_collier_face.png", soleil=(.4, .8, .7), ombre=False); moyennes(Q, mc, ma, F, .006)
cote(MOI + "p21_collier_face.png", A + "07_qvp61u.jpg", MOI + "cmp_collier_face.jpg", 850, ("NOUS", "Vrai TBM 960 de 2024 (photo AOPA de face)"))
