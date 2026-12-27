# calage des deux images sur l'escalier releve : cercles des trous de la contremarche (points d'ellipse), puis superposition des aretes
import sys; sys.path.insert(0,".")
import numpy as np
from scipy.optimize import least_squares
from PIL import Image
from rangee3 import Rm, proj, N, ctr
import aretes as AR
im=Image.open("../../recherche/portes/rampe_rangee.jpg").convert("RGB"); O=AR.aretes(["ESC_CONTRE","ESC_LIMON_","ESC_MARCHE_BAS","ESC_MARCHE_MI","ESC_GALET","ESC_PALIERS"],sauf=["ESC_MARCHE_BAS_VIS","ESC_MARCHE_MI_VIS","ESC_PALIERS_AXES"])
if __name__=="__main__":
    q=np.load("cam_rangee_b.npy"); AR.dessine(im,q,"vues/rr_b0.png",(0,830,1200,1640),1.3,O); q=np.load("cam_rangee_a.npy"); AR.dessine(im,q,"vues/rr_a0.png",(0,120,600,820),2.0,O)
