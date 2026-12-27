import sys; src=open(sys.argv[2]+"/leve2.py",encoding="utf-8").read(); exec(src[:src.index('if __name__')])
s2=open(sys.argv[2]+"/top2.py",encoding="utf-8").read(); exec(s2[s2.index("def pj("):s2.index("M=np.array(")].replace("W[0]","4724").replace("W[1]","2657")); ct=np.array(json.load(open(sys.argv[2]+"/topcam.json")))
CAM["T"]=(lambda X: pj(ct,X),ct[:3]); MI=np.array([-1,1,1.]); CAM["TD"]=(lambda X: pj(ct,np.asarray(X,float).reshape(-1,3)*MI),ct[:3]*MI)
if __name__=="__main__":
    table("rendu gauche : bord arriere, marche, diagonale",[(1040,981),(1030,981),(1018,981.3),(1005,981.5),(992,981.7),(989,984),(988.8,992),(988.6,1000),(987,1004),(980,1006.5),(970,1009.5),(963,1012.5),(960.5,1017)],"T")
    table("rendu gauche joint 1018",[(1018,953),(1018,960),(1018,970),(1018,981)],"T"); table("limite rendu",[(1038,989),(1010,1000),(986,1010),(985.5,1040),(986,1100),(985,1200)],"T")
    table("vis gauche",[(1015.5,978.5),(1015,961.5),(986.5,981.5),(983,1002)],"T"); 
    table("rendu droit",[(3680,981),(3701,981),(3728,981.5),(3731,985),(3731,1000),(3734,1004),(3745,1008),(3754,1012),(3760,1016)],"TD"); table("vis droite",[(3703,961.5),(3703.5,978.5),(3733,981.5),(3736.5,1002)],"TD")
    src=open(sys.argv[2]+"/leve.py",encoding="utf-8").read(); i=src.index("FEN=["); k=src.index('if __name__'); exec(src[i:k])
    table("joint interieur N2PD",JI,"N"); table("joint exterieur N2PD",JE,"N"); table("vis N2PD",VI,"N"); table("fenetre N2PD",FEN,"N")
    s4=open(sys.argv[2]+"/leve2.py",encoding="utf-8").read(); i=s4.index("AIR=dict("); exec(s4[i:s4.index("\n",i)].strip())
    for k_,L in AIR.items(): table(k_+" AIR",L,"A")
