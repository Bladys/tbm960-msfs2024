def g(o, c, champ, e="pilote:1", p=1, **k):
    d = dict(oeil=o, cible=c, champ=champ, taille=(1200, 900), etat=e, **k)
    if p: d["porte"] = 1
    return d
V.update({
 "i_poignee": g((8, 12, -130), (21, 18.5, -121.5), 40, expo=1.0),
 "i_poignee2": g((6, 20, -138), (21, 19, -121), 36, expo=1.0),
 "i_fleche": g((17, 9, -125), (23.4, 7.6, -125), 24, expo=.9),
 "i_seuil": g((28, 14, -122), (22, -12, -123), 34, "pilote:1", 0, expo=1.2),
 "i_coffre_ar": g((13, 14, -128), (23, 3, -146), 46, "pilote:0", 0, **INT),
 "i_tamis": g((14, 0, -130), (22.8, -3.5, -139.5), 36, expo=1.0),
 "i_bas_av": g((15, -5, -108), (24, -7, -122), 50, expo=1.2),
})
