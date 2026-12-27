import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
from scene import *
L = "RAYSTUDIO_N530VX"
def tri(m, motif, temps=None, mat=None):
    d = Modele(P + "model/TBM960_%s_LOD0.gltf" % m); o = []
    for s in charge([m], {m: temps or {}}, L):
        if motif in s["noeud"] and (mat is None or mat in s["mat"]): o.append(s)
    return o
def comp(u):
    for dd in ("texture." + L, "texture"):
        f = P + dd + "/" + u
        if os.path.exists(f): return np.asarray(Image.open(f).convert("RGB").resize((2048, 2048), Image.BOX))
def teinte(s, g, nom):
    q = s["UV"][g].mean(1); im = s["im"]; h, w = im.shape[:2]; c = im[(q[:, 1] % 1 * h).astype(int) % h, (q[:, 0] % 1 * w).astype(int) % w, :3].astype(float); a = np.linalg.norm(np.cross(s["V"][g][:, 1] - s["V"][g][:, 0], s["V"][g][:, 2] - s["V"][g][:, 0]), axis=1) / 2; k = comp(s["mat"].split(" ")[0] + "_COMP.png"); r = ""
    if k is not None: k = k[(q[:, 1] % 1 * 2048).astype(int) % 2048, (q[:, 0] % 1 * 2048).astype(int) % 2048].astype(float); r = " occlusion %3.0f rugosite %3.0f metal %3.0f" % tuple(np.average(k, axis=0, weights=a))
    print("%-44s %8.1f cm2  couleur %3.0f %3.0f %3.0f%s" % ((nom, a.sum() * 1e4) + tuple(np.average(c, axis=0, weights=a)) + (r,)))
def norm(s): n = np.cross(s["V"][:, 1] - s["V"][:, 0], s["V"][:, 2] - s["V"][:, 0]); return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-15)
print("== helice, pas de repos :")
for s in tri("HELICE", ""):
    n = norm(s); c = s["V"].mean(1); r = np.hypot(c[:, 0], c[:, 1]); 
    for a, b, t in ((.35, .6, "pied"), (.6, .95, "milieu"), (.95, 1.3, "bout")):
        for av, nom in ((n[:, 2] > .3, "avant"), (n[:, 2] < -.3, "arriere (cote pilote)")):
            g = av & (r > a) & (r < b)
            if g.sum() > 20: teinte(s, g, "%s %s, %s" % (s["mat"], t, nom))
print("== porte cabine, faces du carenage :")
for s in tri("FUSELAGE", "PORTE_CABINE_MESH", mat="FUSELAGE_AR"):
    n = norm(s); c = s["V"].mean(1); teinte(s, n[:, 0] > .3, "dehors (vers la gauche)"); teinte(s, n[:, 0] < -.3, "dedans (vers l'axe)"); teinte(s, n[:, 1] > .5, "dessus"); teinte(s, n[:, 1] < -.5, "dessous"); teinte(s, np.abs(n[:, 2]) > .7, "tranches")
print("== carenage fixe, tranches tournees vers l'arriere pres de la porte :")
for s in tri("FUSELAGE", "FUSELAGE_MESH", mat="FUSELAGE_AR"):
    n = norm(s); c = s["V"].mean(1); g = (c[:, 0] > .45) & (c[:, 1] < -.25) & (c[:, 2] > -5.4) & (c[:, 2] < -4.3); teinte(s, g & (n[:, 2] < -.6), "tranche vers l'arriere"); teinte(s, g & (n[:, 0] < -.3), "dedans"); teinte(s, g & (n[:, 0] > .3), "dehors")
