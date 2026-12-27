import vue as V, etats as E, numpy as np
o=np.array([12.6,22.3,-142.5])
D=E.poste()
V.rend(D,o,V.direction(o,-5.4,-6.7),.62,1600,1000,"e",fichier="p1_pilote.jpg")
o2=V.OEIL; V.rend(D,o2,V.direction(o2,25,-30),.5,1600,1000,"e",fichier="p1_pupitre.jpg")
V.rend(D,(4,22,-138),(0,30.5,-131.5),.5,1600,800,"e",fichier="p1_plafond.jpg")
