import numpy as np, mes as M
np.set_printoptions(precision=2,suppress=True)
print("camera p17",M.O17)
P={"D(siege gauche avion) bas coussin milieu":(880,671),"haut face av":(880,594),"nez bord ext bas":(990,669),"nez bord ext":(1016,628),"bourrelet ext haut":(972,568),"patte ext haut":(955,672),"patte ext bas":(955,678),"jambe ext haut av":(977,706),"jambe ext bas":(977,731),"jambe ext coin":(975,729),"jambe int bas":(827,732),"moquette bord":(985,737),
"G bas coussin milieu":(630,671),"G jambe ext bas":(556,735),"G jambe int bas":(710,734),"G jambe ext haut":(553,710)}
for n,q in P.items():
    print("%-40s"%n,"a=-214:",M.sa("p17",q,-214.),"a=-219.5:",M.sa("p17",q,-219.5),"a=-222.2:",M.sa("p17",q,-222.2),"y=-15.6:",M.sy("p17",q,-15.6))
# points du modele
print("rails/plancher : px de (18,-15.6,-219.5) et (17,-15.6,-222)",M.proj("p17",[(18,-15.6,-219.5),(18,-13.8,-219.5),(18,-13.8,-222.2),(18,-15.6,-222.2),(10.6,-15.6,-219.5)]))
