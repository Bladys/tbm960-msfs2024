from outils_rendu import *
from gltf_np import trs
AXE = trs((-.0057153, -.0019062, -.0001663), (.00872355, -.02617595, .00022843, .99961926))      # noeud TBM960_AXE_HELICE
def avion(etat, tour=0., autres=("CAPOT",)):
    t = dict(drapeau=.13, petit=2.35, inverse=3.31)[etat]; S = net(charge(["HELICE"] + list(autres), {"HELICE": {"PROPELLER_PITCH": t}})); S = [s for s in S if s["noeud"] not in ("PROP_ROTATION_MESH", "CONE_OMBRE")]; a = np.radians(tour); R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    for s in S:
        if s["module"] == "HELICE": s["V"] = (s["V"].reshape(-1, 3) @ R.T @ AXE[:3, :3].T + AXE[:3, 3]).reshape(-1, 3, 3)
    return S
if __name__ == "__main__":
    S = avion("drapeau")
    im, Q, X = rend(S, regarde((1.25, .42, .72), (0, .03, .20), .245), 1200, 950, MOI + "v18_cone.png", soleil=(.5, .75, .2)); noms(S, Q, .01)
    im, Q, X = rend(S, regarde((.95, .85, .42), (.03, .17, .03), .16), 1200, 950, MOI + "v18_decoupe.png", soleil=(.5, .75, .2)); noms(S, Q, .01)
    im, Q, X = rend(S, regarde((1.6, .05, -.02), (0, .05, -.02), .19), 1200, 950, MOI + "v18_jeu.png", soleil=(.8, .5, .2)); noms(S, Q, .01)
    C = "H:/TBM 980/TBM 960/TBM projet tempo/cone/"; cote(MOI + "v18_cone.png", C + "b.png", MOI + "cmp_cone.jpg", 900, ("NOUS (pales en drapeau)", "Vrai TBM 960 (video de visite)")); cote(MOI + "v18_decoupe.png", C + "c_cone.png", MOI + "cmp_decoupe_cone.jpg", 700, ("NOUS", "Vrai TBM 960 (video de visite)"))
