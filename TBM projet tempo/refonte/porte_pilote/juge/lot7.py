def g(o, c, champ, e="pilote:1", p=1, **k):
    d = dict(oeil=o, cible=c, champ=champ, taille=(1200, 900), etat=e, **k)
    if p: d["porte"] = 1
    return d
V.update({
 "j_poignee": g((7, 19, -130), (21.8, 20.3, -127.5), 40, expo=1.0),
 "j_habil": g((11.4, 25.2, -135), (22.6, 10.5, -147.5), 24, "pilote:0", 0, **INT),
 "j_hold": g((15, 9, -127), (23.4, 6.4, -126.4), 24, "pilote:0", 0, **INT),
 "j_montant": g((40, 10, -137), (22.5, 7, -115), 34, "pilote:1", 0, expo=1.2),
})
