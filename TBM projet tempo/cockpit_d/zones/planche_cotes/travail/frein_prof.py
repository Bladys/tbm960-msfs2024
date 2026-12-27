# frein_prof.py : profil du chant avant de la lame (le long de la lame, z') : 03e, position ON, plan median horizontal passant par l'axe du cylindre
exec(open("frein_03e.py",encoding="utf-8").read().split("for nm,q in CAMS.items():")[0])
zo=lambda a,b:(370+a*1.0365/7,320+b*1.0365/7)     # de l'image z_03e_zoom affichee vers la photo
pts={"bout gauche, haut":(118,570),"bout gauche, bas":(125,638),"bout g. milieu":(118,602),"trait g.":(404,603),"trait 1/4":(465,598),"trait milieu":(530,590),"trait 3/4":(600,565),"trait d.":(657,545)}
for nm,q in CAMS.items():
    yc,zf=(2.26,17.5) if nm=="centre libre" else (2.40,18.7)
    loc=np.array([(-319.5,-20.7),(-299.9,-41.3),(-362.9,-56.75),(-276.1,-56.75)]); h=lambda a,b:(400+(a-147)/4.885,100+(b-245)/4.885); m=np.array([h(605,1336),h(750,1683),h(118,1843),h(973,1975)]); d=(m-proj(q,O.H_de("bas",loc[:,0],loc[:,1],0.0))).mean(0)
    px=lambda a: proj(q,P0+np.c_[-np.atleast_2d(np.array(a,float))[:,0],np.atleast_2d(np.array(a,float))[:,1],-np.atleast_2d(np.array(a,float))[:,2]]/25.4)+d
    print(nm)
    for k,c in pts.items():
        s=least_squares(lambda w:px([(w[0],yc,w[1])])[0]-np.array(zo(*c)),[0,25]).x; print("   %-18s le long %.1f  z' %.1f"%(k,s[0],s[1]))
