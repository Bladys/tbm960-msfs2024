import numpy as np
SEM="""webTL 1714.8 151.3 1.414;webTR 2171 137.4 1.431;padTL 1912.6 213.9 1.44;padTR 1991.6 208.8 1.43;padBL 1914.5 265.7 1.44;padBR 1994.8 261.9 1.44;earTL 1798.9 289.7 1.508;earTR 1867.8 288.4 1.488;earBL 1800.8 409.1 1.494;earIn 1872.8 396.5 1.497;yelTL 1718 292 1.506;yelTR 1764 289.7 1.467;yelBL 1747 437.6 1.475;yelBR 1788 428.7 1.468;lampS1 2036.5 402.2 1.58;lampS2 2109.2 400.9 1.58;lampS3 2072.5 471.7 1.579;lampS4 2013.1 318.8 1.584;op1 2072.5 340.9 1.581;op2 2020.7 361.7 1.58;op3 2124.3 359.8 1.582;op4 1992.9 409.1 1.58;op6 2072.5 394.6 1.581;op7 2046.6 438.2 1.579;op8 2097.8 436.9 1.579;op9 2003.6 465.4 1.579;op10 2142 461.6 1.58;op11 2045.3 502.7 1.576;op12 2101 502 1.577;ringLft 1932.5 425 1.58;ringRgt 2213.5 425 1.58;lampBlkL 1941 425 1.58;lampBlkR 2204.6 425 1.58;ringTop 2073 279 1.58;ringBot 2073 571 1.58;
dLhinge 2317 126.7 1.679;dLfl1 2304.4 229.7 1.673;dLfl2 2255.1 257.5 1.625;dLfbo 2287.4 495 1.665;dLfbi 2247.6 445.2 1.61;dRfl1 1605.5 250.5 1.657;dRfl2 1656 289.7 1.607;dRfbo 1664.3 512 1.652;dRfbi 1697.8 466 1.589;
bolt1 1932 547 1.513;bolt2 1934 633.5 1.525;brTL 1947.5 528.5 1.522;brTR 1970 526.5 1.572;brBR 1976 662.5 1.523;trayR2 2095 616 1.523;clampS 2115 585 1.53;clampB 2076 622.5 1.529;
redTL 1954.5 696.5 1.552;redTR 1993.5 696 1.553;redML 1955.5 728.5 1.559;redMR 1994 727.5 1.559;redBL 1956.5 745 1.562;redBR 1995 746 1.562;stR_TL 1846.5 711 1.533;stR_BL 1849 747.5 1.537;stR_hole 1869.5 731.5 1.535;stL_TR 2081.5 703 1.536;stL_BR 2083 735 1.541;stL_hole 2060 724.5 1.536;
apW1 1944.5 810 1.783;apW2 1995 810 1.783;apCapTip 2097.5 820 1.757;apBarrelEnd 1861 800 1.559;lkBLi 1911 1097.5 1.582;lkBRi 2061.5 1091.5 1.594;lkBR 2103.5 1091 1.588;lkBL 1868.5 1098.5 1.594;lkHole 1949 946 1.675;plug 1986.5 1047.5 1.611;bossL 1916 1070 1.607;bossR 2054 1070 1.603;bossC1 2028.5 1081.5 1.607;bossC2 2043.5 1052.5 1.612;ringL 1887 1150 1.51;holeL 1931 1151 1.502;holeR 2041 1147 1.515;
ch1 2159 1078.5 1.528;ch2 2113.5 1104.5 1.532;ch3 2129 1140 1.525;ch4 2211 1160 1.541;ch5 2225 1174 1.542;armO3 2258 1200 1.514;ar1 2212 1240 1.5525;ar2 2227 1299 1.561;ar3 2208 1355 1.5695;ar4 2218 1402 1.577;ar5 2236 1443 1.582;ar6 2236 1487 1.588;ar7 2233 1510 1.593;ar8 2248 1581 1.607;ar9 2250 1633 1.621;footBolt 2268 1611 1.637;pinCap 2095 877 1.319;pinCapB 2080 900 1.315;hubEnd 1827 1615 1.612;barTop 1857 507 1.449;barMid 1854 630 1.435;webMid 1880 404 1.48;web2 1872 448 1.465;pisR 2026 915 1.475;colL 1887 897 1.467"""
def load(path='sfm_p.npy'):
    from sfm_core import rot,B
    p=np.load(path); return p[:3],rot(p[3:6])@B,p[6],p[7],p[8],p
if __name__=='__main__':
    C,R,f,al,be,p=load(); out={}
    for s in SEM.replace('\n','').split(';'):
        n,u,v,h=s.split(); u,v,h=float(u),float(v),float(h); zc=1/(al*h+be); P=C+R.T@np.array([(u-1920)/f*zc,(v-1080)/f*zc,zc]); out[n]=P*1000
    for n,P in out.items(): print('%-9s x%7.1f y%7.1f z%7.1f'%(n,*P))
    d=lambda a,b: np.linalg.norm(out[a]-out[b])
    print('ring outer',d('ringLft','ringRgt'),'vert',d('ringTop','ringBot'),'black',d('lampBlkL','lampBlkR'),'pad',d('padTL','padTR'),d('padTL','padBL'),'red w',d('redTL','redTR'),'h',d('redTL','redBL'))
    print('doors front lower corner spacing',d('dLfbo','dRfbo'),'height L',d('dLfl1','dLfbo'),'hinge-corner',d('dLhinge','dLfbo'))
    np.save('pts.npy',out,allow_pickle=True)
