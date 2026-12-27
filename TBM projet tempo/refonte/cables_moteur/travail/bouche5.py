from bouche2 import *
import bouche as BO
print("bord haut du conduit"); 
for r in suit("906", [(796, 1146), (850, 1169)], "877", [(320, 1180), (358, 1208), (385, 1226), (410, 1243), (432, 1258), (452, 1270)], 9): print([round(float(q), 2) for q in r[:4]], [round(float(q)) for q in r[4:8]], r[8])
print("bord haut de la levre");
for r in suit("906", [tuple(q) for q in BO.R906], "877", [tuple(q) for q in BO.R877], 7): print([round(float(q), 2) for q in r[:4]], [round(float(q)) for q in r[4:8]], r[8])
print("cables sous le conduit (906 (770,1165)-(850,1205), 877 (312,1218)-(415,1285))")
for r in suit("906", [(772, 1163), (800, 1180), (850, 1203)], "877", [(300, 1205), (312, 1217), (345, 1243), (380, 1268), (415, 1288), (440, 1300)], 12): print([round(float(q), 2) for q in r[:4]], [round(float(q)) for q in r[4:8]], r[8])
