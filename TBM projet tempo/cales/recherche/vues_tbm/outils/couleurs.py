import numpy as np
from PIL import Image
PV="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"; PR="H:/TBM 980/TBM 960/TBM projet tempo/cales/recherche/vues_tbm/produit/"
A=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg"; B=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237651_3840.jpg"; C=PV+"TBM930_N2PD_2018-05-28_arriere_exact_spoiler_leve_5760.jpg"
Z=[("N2PD bande jaune AV",C,(2915,2368,2985,2371)),("N2PD bande jaune D",C,(3800,2440,3880,2443)),("N2PD bande rouge G",C,(2330,2488,2435,2491)),("N2PD caoutchouc G, haut",C,(2330,2468,2435,2482)),("N2PD caoutchouc G, bas",C,(2330,2500,2435,2518)),("N2PD caoutchouc D",C,(3800,2452,3890,2472)),("N2PD anneau D",C,(3749,2445,3751,2462)),("N2PD anneau G",C,(2471,2485,2474,2505)),
("N2PD sol ombre",C,(2330,2532,2500,2538)),("N2PD pneu",C,(2330,2400,2360,2450)),
("F-HAHF 554 bande G",A,(1680,1595,1687,1599)),("F-HAHF 651 bande G",B,(1858,1636,1870,1640)),("F-HAHF 651 bande D",B,(1605,1489,1612,1493)),("F-HAHF 651 bande D ar",B,(1730,1486,1735,1491)),("F-HAHF 554 disque G av",A,(1703,1605,1716,1618)),("F-HAHF 554 disque G ar",A,(1881,1604,1893,1617)),("F-HAHF 554 disque D av",A,(1596,1470,1602,1482)),("F-HAHF 651 disque D av",B,(1619,1493,1626,1506)),
("F-HAHF 554 bout G av",A,(1700,1588,1712,1598)),("F-HAHF 651 face nervuree G",B,(1860,1616,1885,1630)),("F-HAHF 554 face nervuree G",A,(1688,1576,1700,1590)),("F-HAHF 651 nervures D",B,(1605,1474,1615,1482)),("F-HAHF 554 pneu D",A,(1650,1465,1680,1480)),("F-HAHF 554 sol",A,(1700,1650,1900,1670)),
("produit 950150 bande",PR+"Tarmac_950150_noir_300x155x130_3.9kg.jpg",(900,700,1000,760)),("produit 950150 nervures",PR+"Tarmac_950150_noir_300x155x130_3.9kg.jpg",(900,480,1100,560)),("cat 2015 bande",PR+"tarmac_228.jpg",(300,260,360,290)),("cat 2015 nervures",PR+"tarmac_228.jpg",(300,170,400,220)),("cat 2015 anneau",PR+"tarmac_228.jpg",(660,495,760,520))]
for n,f,b in Z:
    a=np.asarray(Image.open(f).convert("RGB").crop(b),float).reshape(-1,3); m=np.median(a,0); print("%-30s med RGB %3d %3d %3d  #%02X%02X%02X  ecart-type %.0f"%(n,*m,*m.astype(int),a.std(0).mean()))
