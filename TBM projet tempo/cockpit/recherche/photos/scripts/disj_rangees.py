# découpe les têtes de boutons de chaque rangée dans la vue redressée et les range en planche annotée
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = np.load("c/dj_h.npy"); im = Image.open("img/tbmaero/dashboard-2022-retouches-RVB.jpg").convert("RGB")
def crop(vx, vy, w=70, h=56, k=4):   # centre en px de c/dj_v.jpg (échelle 1,15, origine figure 40,150)
    x0, y0 = 40 + (vx-w/2)/1.15, 150 + (vy-h/2)/1.15; s = 1/(1.15*k)
    M = H @ np.array([[s, 0, x0], [0, s, y0], [0, 0, 1]]); M /= M[2, 2]
    return im.transform((w*k, h*k), Image.PERSPECTIVE, tuple(M.flatten()[:8]), Image.BICUBIC)
R = {
 "R1": [("ESS BUS 1",153,540),("PFD 1",278,540),("COM 1",405,540),("GPS/NAV 1",530,540),("ADC 1",655,540),("ENG AFR 1",783,540),("ENG AFR 2",905,540),("FUEL G 1",1028,540),("FUEL G 2",1153,540),("FADEC A",1277,540)],
 "R2": [("ESS BUS 2",165,750),("PASS MASKS",288,748),("STBY INSTR",413,748),("AUDIO",540,748),("TOUCH 1",660,745),("XPDR 1",783,745),("AHRS 1",905,745),("LDG SIG",1025,742),("CPCS 1",1145,742),("CAB BLEED",1272,738)],
 "R3": [("AP CTRL",173,955),("PFD 2",297,955),("COM 2",418,955),("GPS/NAV 2",540,950),("ADC 2",665,948),("XPDR 2",785,945),("VDL",905,943),("(8)",1040,943),("(9)",1155,943),("IGNITION",1270,940)],
 "R4": [("AIRFR DE ICE",182,1155),("INERT",305,1150),("R WS",425,1147),("PITOT L",547,1145),("TOUCH 2",665,1142),("STORM",787,1140),("AHRS 2",907,1137),("STROBE",1023,1132),("SHAKER",1147,1130),("HOME SAFE",1268,1128)],
 "R5": [("ICE DETEC",197,1342),("PROP",313,1342),("ICE LIGHT",432,1340),("FLAPS SIG",553,1332),("AIR COND",670,1332),("CPCS 2",793,1328),("A/C COMP",913,1308),("NAV/REC",1028,1315),("CAB DOORS",1147,1308),("FADEC B",1252,1305)],
 "R6": [("MFD",325,1517),("CABIN",440,1517),("PANEL LT",560,1512),("TAS",677,1508),("WXR",793,1502),("DATA LINK",908,1492),("LDG CONT",1028,1490),("SATCOM",1140,1485)],
 "R7": [("OXY PRESS",340,1692),("L WS",457,1690),("PITOT R",570,1688),("AOA",683,1682),("RADIO ALT",797,1675),("DME",915,1668),("FUEL SEL",1028,1660)],
 "R8": [("EMER LT",318,1885),("GND CLR",430,1882),("ACCESS",545,1878),("EPS",660,1868),("(5)",785,1858)]}
for grp, noms in (("a", ["R1","R2","R3","R4"]), ("b", ["R5","R6","R7","R8"])):
    P = Image.new("RGB", (10*284, 4*250), (40, 40, 40)); d = ImageDraw.Draw(P)
    for j, r in enumerate(noms):
        for i, (n, x, y) in enumerate(R[r]):
            P.paste(crop(x, y), (i*284, j*250+22)); d.text((i*284+4, j*250+4), r+" "+n, fill=(255, 230, 90))
    P.save("c/dj_tetes_%s.jpg" % grp, quality=92); print(P.size)
