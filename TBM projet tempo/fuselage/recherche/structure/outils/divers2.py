import sys; sys.path.insert(0,sys.argv[1])
exec(open(sys.argv[1]+"/divers.py").read().split('print("N980DH')[0])
xa=np.array([2.0,2.26,3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.80,.847,.93,.96,.93,.90,.763,.55,.36,.25])
def montre(titre,cams,items,x0=4.,z0=.5):
    print("==",titre)
    for n,p in items:
        s="   ".join("%.3f / Z %.3f"%tuple(peau(c,p,x0,z0)) for c in cams); print(f"   {n:34s} {s}")
montre("960 (2024) carenage emplanture gauche : bras/Z avec 960b puis 960c",(c1,c3),[(f"vis {i+1}",p) for i,p in enumerate([(2407,2301),(2475,2254),(2515,2222),(2546.5,2211),(2574,2200.5),(2600,2192),(2624,2186),(2647,2178),(2672,2171),(2692,2167),(2710,2163),(2727.5,2161),(2737,2160)])]+[("col. 2 vis b",(2670,2192)),("col. 2 vis c",(2671,2236)),("joint vertical haut",(2738,2140)),("joint vertical vis b",(2736,2206)),("joint vertical bas",(2744,2262)),("bord haut a",(2430,2265)),("bord haut b",(2480,2222)),("bord haut c",(2530,2193)),("bord haut d",(2600,2168)),("bord haut e",(2680,2151)),("bord haut f",(2738,2140)),("bord haut g",(2786,2136))])
montre("960 (2024) flanc avant gauche",(c1,c3),[("porte bagages haut",(2400,2060)),("porte bagages coin haut AV",(2350,2066)),("porte bagages bord AV",(2325,2120)),("porte bagages bord AR a",(2477,2135)),("porte bagages bord AR b",(2472,2165)),("porte bagages coin bas AR",(2462,2183)),("point brillant",(2316,2127)),("fente oblique bas",(2516,2168)),("fente oblique haut",(2525,2153)),("tiret clair",(2452,2012)),
("plaquette claire AV-bas",(2236,2236)),("plaquette claire AV-haut",(2245,2224)),("plaquette claire AR-haut",(2264,2221)),("plaquette claire AR-bas",(2258,2233)),("rond pale",(2247,2181)),("fente claire bas",(2155,2257)),("fente claire haut",(2167,2234)),("losange orange",(2272,2270)),("point sombre bande",(2245,2277)),("trait clair bas",(2324,2258)),("joint capot bande",(2046,2145)),("vis joint capot",(2040,2152)),("point blanc",(2013,2044))],3.3,.5)
montre("N980DH flanc avant gauche",(c2,),[("fente sombre AV",(3861.5,1880.5)),("fente sombre AR",(3874,1877.5)),("marque 2",(3885,1891)),("marque 3 AV",(3911,1885)),("marque 3 AR",(3919,1881.5)),("point clair",(3896,1841)),("marque AV",(3823,1889))],3.,.5)
