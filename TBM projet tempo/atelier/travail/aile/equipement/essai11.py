from lignes import *
import glob
C = json.load(open(ICI + "/cams.json"))["eb554"]
# extremite interieure du boudin exterieur, vue sur hegm et n694 : x selon le decalage du bord d'attaque
def coup(k, L, da):
    c = dict(CA[k]); c["pos"] = c["pos"] - np.array([0, 0, da]); return coupe(c, L, dans_aile, 60 if k == "hegm" else 900, 260 if k == "hegm" else 1700, 12000 if k == "hegm" else 40000)
Hb = [(3180 + x / 2.4, 1150 + y / 2.4) for x, y in [(1200, 520), (1100, 640), (1000, 760), (900, 930), (820, 1100), (760, 1300), (755, 1500), (800, 1640), (900, 1760), (1040, 1832)]]
Nb = N_([(1550, 412), (1500, 480), (1465, 560), (1450, 640), (1455, 700), (1490, 740)])
Ab = A_([(388, 530), (450, 580), (520, 640), (570, 690), (600, 740), (608, 755)])
for da in (0, .5, 1.0, 1.5):
    P = coup("hegm", Hb, da); print("da %.1f hegm x" % da, P[:, 0].round(2).tolist()); Q = coup("n694", Nb, da); print("       n694 x", Q[:, 0].round(2).tolist())
    c = dict(CA["a980"]); c["pos"] = c["pos"] - np.array([0, 0, da]); P = coupe(c, Ab, dans_aile, 300, 1400, 30000); print("       a980 x (cote emplanture)", P[:, 0].round(2).tolist())
