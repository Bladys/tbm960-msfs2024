import vue as V
from mires import *
D = V.Poste(); D.ajoute("TBM960_FUSELAGE", 0, dossier=V.SORTIE_F)
mire(D, H_PY(0, -119.5), 3.7, 16, 1400, 1400, "nu_pylone.jpg", .5)
mire(D, m_inc(10.4, 6.4), 3.0, 14, 1600, 1100, "nu_train_parc.jpg", .5)
mire(D, m_pla(1.0, 31.4), 2.6, 12, 1800, 1000, "nu_plafond_m.jpg", .5)
mire(D, m_pla(9.0, 31.4), 2.6, 12, 1400, 1000, "nu_plafond_g.jpg", .5)
mire(D, m_pla(-6.0, 31.4), 2.6, 12, 1800, 1000, "nu_plafond_d.jpg", .5)
