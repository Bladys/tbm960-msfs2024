# -*- coding: utf-8 -*-
"""donnees.py : ce que portent le panneau superieur et le panneau de disjoncteurs. Sans bpy.
Panneau superieur : arc (mm, + vers la gauche de l'avion) et s (mm, depuis le bas des cadres), releves sur trois images de la video de reference calees ensemble (travail/mesures/panneau2.py).
Disjoncteurs : faits_commandes ch. 5, faits_photos ch. 3.7, places de faits_cotes ch. 4.1."""
LIM = [258.5, 162.3, 80.5, -52.8, -187.6, -224.9, -273.5]                       # limites des cadres
CADRES = [("EXT LIGHTS", 212.0), ("INT LIGHTS", 121.4), ("ELECTRIC POWER", 12.0), ("ENGINE / FUEL", -121.0), ("AP / TRIMS", -206.8), ("ELT", -249.6)]
BORD = dict(u0=-280.5, u1=284.7, v0=-3.4, v1=60.8, r=11.0)                      # contour visible ; la tole continue 3 mm au-dela
OFF_ = 17.0                                                                       # demi-debattement des leviers, degres

# textes : (arc, s, texte, hauteur, alignement). droite : le bord droit du texte est a cet arc
GN, GP = 3.1, 2.0                                       # capitales des noms et des positions
TEXTES = [
    (268.5, 18.4, "TEST", GN, "centre"), (250.4, 39.6, "LDG", GP, "droite"), (250.4, 32.0, "TAXI", GP, "droite"), (250.4, 24.4, "OFF", GP, "droite"), (217.4, 40.9, "ON", GP, "droite"), (217.4, 25.2, "OFF", GP, "droite"),
    (207.4, 18.7, "PULSE", GN, "centre"), (192.2, 18.7, "NAV", GN, "centre"), (177.2, 18.7, "STROBE", GN, "centre"), (141.4, 18.0, "PANEL", GN, "centre"),
    (118.4, 40.9, "ON", GP, "droite"), (118.4, 25.2, "OFF", GP, "droite"), (108.6, 18.7, "CABIN", GN, "centre"), (93.2, 18.7, "ACCESS", GN, "centre"),
    (70.4, 38.4, "MAIN", GN, "centre"), (55.2, 38.4, "ST-BY", GN, "centre"), (62.9, 26.2, "GENERATOR", GN, "centre"), (62.9, 20.3, "RESET", GN, "centre"),
    (29.7, 33.1, "GPU", GP, "droite"), (29.7, 25.8, "BATT", GP, "droite"), (29.7, 18.8, "OFF", GP, "droite"), (-4.3, 33.1, "ST-BY", GP, "droite"), (-4.3, 25.9, "MAIN", GP, "droite"), (-4.3, 19.0, "OFF", GP, "droite"),
    (18.6, 11.2, "SOURCE", GN, "centre"), (-14.4, 11.2, "GENERATOR", GN, "centre"),
    (-60.2, 38.1, "RUN", GP, "droite"), (-60.2, 22.8, "OFF", GP, "droite"), (-71.4, 13.4, "ENGINE", GN, "centre"), (-71.6, 7.7, "MODE", GN, "centre"), (-87.4, 41.3, "AUTO / ON", GP, "centre"), (-89.0, 13.9, "IGNITION", GN, "centre"),
    (-104.0, 39.2, "AUTO", GP, "droite"), (-104.0, 31.6, "ON", GP, "droite"), (-104.0, 24.1, "OFF", GP, "droite"), (-114.8, 14.6, "AUX", GN, "centre"), (-114.8, 8.9, "BP", GN, "centre"),
    (-130.4, 41.8, "AUTO / MAN", GP, "centre"), (-131.0, 14.7, "FUEL", GN, "centre"), (-131.0, 9.0, "SEL", GN, "centre"), (-146.8, 14.9, "SHIFT", GN, "centre"),
    (-161.6, 41.6, "ON /", GP, "droite"), (-161.6, 38.1, "ABORT", GP, "droite"), (-161.6, 30.8, "OFF", GP, "droite"), (-173.0, 14.8, "STARTER", GN, "centre"),
    (-199.6, 39.5, "ON", GP, "droite"), (-199.6, 31.8, "AP OFF", GP, "droite"), (-199.6, 24.1, "OFF", GP, "droite")]

# disjoncteurs de la plaque : rangee -> [(nom, ampere, collerette)] ; None = place nue ; ampere "" = place bouchee ; nom commun a deux places : COMMUNS
# places des ecrous, relevees sur les photos 07a et 07b avec leurs cameras calees ensemble (travail/mesures/cam07ab.py) : pas de 18,0 mm, ecart type 0,3 mm
U_COL = [-73.8, -55.8, -37.8, -19.8, -1.8, 16.2, 34.2, 52.2, 70.2, 88.2]
V_RANG = [87.0, 61.6, 36.2, 11.2, -14.4, -39.5, -65.0, -92.4]
FILETS = [104.8, 78.9, 53.4, 28.1, 3.1, -47.7, -73.6, -106.0]                    # traits de separation, de haut en bas (v, mm)
RANGS = [
    (9, 0, [("ESS\nBUS 1", "10", None), ("PFD 1", "5", None), ("COM 1", "7½", None), ("GPS/\nNAV 1", "5", None), ("ADC 1", "3", None), ("1", "5", None), ("2", "5", None), ("1", "3", None), ("2", "3", None), ("FADEC\nCH.A", "7½", "rouge_collerette")]),
    (19, 0, [("ESS\nBUS 2", "10", None), ("PASS\nMASKS", "3", None), ("STBY\nINSTR", "3", None), ("AUDIO", "5", None), ("TOUCH\nCTRL 1", "3", None), ("XPDR 1", "3", None), ("AHRS 1", "3", None), ("LDG\nSIG", "3", None), ("CPCS\nPWR1", "2", None), ("CAB\nBLEED", "5", None)]),
    (29, 0, [("AP CTRL", "5", None), ("PFD 2", "5", None), ("COM 2", "7½", None), ("GPS/\nNAV 2", "5", None), ("ADC 2", "3", None), ("XPDR 2", "3", None), ("VDL", "10", None), None, None, ("IGNITION", "7½", None)]),
    (39, 0, [("AIRFRAME\nDE ICE", "5", None), ("INERT\nDE ICE", "2", None), ("R WS\nDE ICE", "10", None), ("PITOT L", "10", None), ("TOUCH\nCTRL 2", "3", None), ("STORM", "", None), ("AHRS 2", "3", None), ("STROBE\nLIGHT", "7½", None), ("SHAKER", "2", None), ("HOME\nSAFE", "5", None)]),
    (49, 0, [("ICE\nDETEC", "15", None), ("PROP\nDE ICE", "15", None), ("ICE\nLIGHT", "3", None), ("FLAPS\nSIG", "3", None), ("AIR\nCOND", "5", None), ("CPCS\nPWR2", "2", None), ("A/C\nCOMP", "5", None), ("NAV/RECOG\nLIGHT", "3", None), ("CABIN\nDOORS", "3", None), ("FADEC\nCH.B", "7½", "rouge_collerette")]),
    (59, 1, [("MFD", "5", None), ("CABIN", "3", None), ("PANEL\nLIGHT", "3", None), ("TAS", "7½", None), ("WXR", "5", None), ("DATA\nLINK", "5", None), ("LDG\nCONT", "3", None), ("SATCOM", "3", None), ("SATCOM\nHEATER", "3", None)]),
    (68, 1, [("OXYGEN\nPRESS", "3", None), ("L WS\nDE ICE", "10", None), ("PITOT R\n& STALL", "15", None), ("AOA", "2", None), ("RADIO\nALTI", "3", None), ("DME", "3", None), ("FUEL\nSEL", "3", None), ("AUX\nBP", "5", None), ("ADF", "", None)]),
    (77, 1, [("EMER\nLIGHT", "3", None), ("GND\nCLR", "3", None), ("ACCESS", "5", None), ("EPS", "7½", None), None, ("TAXI\nLIGHT", "3", None), ("LH LDG\nLIGHT", "3", None), ("RH LDG\nLIGHT", "3", None), ("PULSE\nSYST", "3", None)])]
COMMUNS = [("ENGINE AIRFRAME", 14, 15), ("FUEL GAGE", 16, 17)]                   # titre commun au-dessus de deux places
# bande haute : code, u, nom, ampere, collerette (RUD TRIM a MASTER releves sur 07b ; les trois autres sur l'avion F-WWRJ, disj_ww)
BANDE = [(3, -45.5, "AP SERVOS", "7½", None), (4, -20.4, "FLAPS", "20", None), (5, 4.5, "AIL TRIM", "3", None), (6, 29.3, "RUD TRIM", "3", "bleu_collerette"), (7, 56.0, "LDG GEAR", "35", "blanc_collerette"), (8, 83.5, "MASTER", "1", "vert_collerette")]
BARRES = [("ESS BUS 1", 104.0, 79.2, "clair"), ("ESS BUS 2", 78.6, 53.9, "clair"), ("BUS 1", 52.9, 3.4, "vert_fonce"), ("BUS 2", 2.8, -47.4, "vert_clair"), ("BUS 3", -48.0, -73.0, "vert_clair"), ("BATT BUS", -74.2, -105.3, "rouge")]


def disjoncteurs():
    """(numero, rangee, u, v, nom, ampere, collerette) ; ampere None = place nue, "" = bouchee."""
    out = []
    for (n0, dec, L), v in zip(RANGS, V_RANG):
        for i, e in enumerate(L): out.append((n0 + i, RANGS.index((n0, dec, L)) + 1, U_COL[i + dec], v) + (e if e else (None, None, None)))
    return out


if __name__ == "__main__":
    import json
    j = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/faits_msfs_technique.json", encoding="utf-8"))["disjoncteurs"]; F = {e["code"]: (e["gravure"], e["barre"]) for e in j}; D_ = disjoncteurs(); print(len(D_), "places sur la plaque ;", sum(d[5] not in (None, "") for d in D_) + len(BANDE), "tetes ;", sum(d[5] == "" for d in D_), "bouchees ;", sum(d[5] is None for d in D_), "nues")
    for d in D_:
        c = "DIS-%03d" % d[0]; print(c, repr((d[4] or "-").replace("\n", " ")), d[5], "|", F.get(c))
