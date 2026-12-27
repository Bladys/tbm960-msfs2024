from pbr import *
from PIL import Image, ImageOps
S = charge_pbr(["FUSELAGE", "AILE_GAUCHE", "TRAIN_GAUCHE"], dict(TRAIN_GAUCHE=dict(TRAIN_PRINCIPAL_G=6.6667)))
im, Q, mc, ma, F = rp(S, regarde((5.1, -2.35, 3.9), (1.40, -.545, -4.12), .048), 1200, 750, MOI + "travail/p29_portes_fermees.png", soleil=(.6, -.3, .5), ombre=False)
P = "../../ailes/recherche/train_puits/images/officiel_TBM960_Sirocco_dessous_avant_1920.jpg"; i = Image.open(P).convert("RGB").crop((1540, 700, 1812, 870)).resize((1200, 750), Image.LANCZOS); ImageOps.autocontrast(i, cutoff=.5).save(MOI + "travail/sirocco_c.png")
cote(MOI + "travail/p29_portes_fermees.png", MOI + "travail/sirocco_c.png", MOI + "cmp_portes_fermees.jpg", 750, ("NOUS, train rentre", "Photo officielle d'un TBM 960, train rentre (agrandie, contraste pousse)"))
