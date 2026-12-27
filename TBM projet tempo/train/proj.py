import json,numpy as np
C=json.load(open("cameras.json"))
def pj(k,X): c=C[k]; Y=np.array(c["R"])@np.asarray(X,float)+np.array(c["t"]); return np.array(c["c"])+c["f"]*Y[:2]/Y[2]
if __name__=="__main__":
    for n,X,m in [("joint av bas porte",(-20.25,-6.12,-35.15),(4750,2111)),("joint ar bas porte",(-25.62,-7.28,-73.15),(4227,2125)),("porte D av haut",(-6.0,-24.0,-44.9),(4699,2349)),("porte D ar haut",(-6.4,-25.1,-87.9),(4120,2356)),("essieu bout D",(-1.6,-47.6,-46.3),(4701,2680))]:
        print("n961",n,np.round(pj("n961",X),1),m)
    L=lambda x0,y0,w:(lambda X,Y:(x0+X*w/1172,y0+Y*w/1172)); L2=L(200,1100,1500); h=L(1050,1700,600)
    for n,X,m in [("pointe",(0,0,21.95),L2(115,326)),("joint av porte",(20.25,-6.12,-35.15),L2(612,392)),("joint ar porte",(25.62,-7.28,-73.15),L2(953,408)),("porte G av haut",(6.0,-24.0,-44.9),h(106,180)),("porte G ar haut",(6.4,-25.1,-87.9),h(1032,208)),("essieu bout G",(4.95,-47.6,-46.3),(1123.1,2056))]:
        print("fhahf",n,np.round(pj("fhahf",X),1),np.round(m,1))
