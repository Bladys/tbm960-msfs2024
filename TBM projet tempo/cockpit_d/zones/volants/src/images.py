# -*- coding: utf-8 -*-
"""Images de la zone. images.py -- <fichier.blend> <haut|bas> vue [vue...] ; ou fait(mode, vues) dans la meme session"""
import sys, os; S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/"; sys.path[:0] = [S + "socle", S + "zones/volants/src"]
from atelier import *
import matieres as MA, rendu as RE
from cotes import *
Vd = S + "zones/volants/"; im = Vd + "travail/images/"
H = lambda x, y, z: (XV + x / 25.4, YV + y / 25.4, AV + z / 25.4)
V = dict(oeil=lambda n: RE.oeil(n, 0, -24), genoux=lambda n: RE.oeil(n, 0, -46), volant=lambda n: RE.vise(H(0, 40, 10), n, d=640, cap=-26, site=20, champ=34), ext=lambda n: RE.vise(H(112, 92, 10), n, d=330, cap=-38, site=24, champ=30), int=lambda n: RE.vise(H(-112, 92, 10), n, d=330, cap=-30, site=22, champ=30), moyeu=lambda n: RE.vise(H(0, 5, 0), n, d=330, cap=-20, site=20, champ=30), dos=lambda n: RE.vise(H(30, 20, 40), n, d=520, cap=-125, site=12, champ=36), cuir=lambda n: RE.vise(H(105, 10, 5), n, d=300, cap=-35, site=15, champ=28), ped=lambda n: RE.vise((PX, -9.5, -105.5), n, d=760, cap=8, site=42, champ=32), pedale=lambda n: RE.vise((PX + PDX, -8.0, -105.5), n, d=380, cap=18, site=30, champ=34), ph=lambda n: (RE._camera(np.array([32.33, 8.09, -136.7]), np.array(H(0, 38, -5)), 27), RE.fait(n)), phe=lambda n: (RE._camera(np.array([32.33, 8.09, -136.7]), np.array(H(128, 25, -20)), 13), RE.fait(n)), phi=lambda n: (RE._camera(np.array([32.33, 8.09, -136.7]), np.array(H(-130, 25, -20)), 11), RE.fait(n)), pil=lambda n: (RE._camera(RE.R.OEIL, np.array(H(0, 48, 0)), 38), RE.fait(n)), poi=lambda n: RE.vise((22.6, -.4, -112.4), n, d=330, cap=78, site=10, champ=28), droit=lambda n: RE.vise((-XV, YV + 1.6, AV + .4), n, d=640, cap=26, site=20, champ=34))
DECOR = []
def decor(zones=("planche_cotes", "planche_centre", "console", "coque", "sieges")):
    """formes basses des zones voisines, seulement pour situer les volants dans le poste (images)"""
    import assemble as AS
    B = coll("BAS"); Z, df = AS.reunit(list(zones)); AS.finitions(Z)
    for O in Z.values():
        for o in O: B.objects.unlink(o); DECOR.append(o)
    [print("decor :", d) for d in df]
    for z in Z:
        m = bpy.data.materials.get(ZONES[z]); d = os.path.join(D, "zones", z, "sortie", "texture")
        if m is not None and AS.cartes(z, Z[z]): MA.texturee(ZONES[z], d)
def fait(mode, vues, nom=None):
    os.makedirs(im, exist_ok=True); RE.montre(haut=mode == "haut")
    if not DECOR:                                          # sans la planche, le fourreau cache derriere elle n'a rien a faire sur l'image
        for o in bpy.data.objects:
            if o.name.startswith(("VOL_001_FIXE", "VOL_012_FIXE")): o.hide_render = True
    for v in vues: V[v](im + "%s_%s.png" % (nom or mode, v)); print("image", v, flush=True)
def charge(f):
    vide()
    with bpy.data.libraries.load(Vd + f, link=False) as (src, dst): dst.collections = [c for c in ("BAS", "HAUT") if c in src.collections]
    for c in dst.collections: bpy.context.scene.collection.children.link(c)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; charge(a[0]); import construit; MA.habille(); RE.prepare("studio"); fait(a[1], a[2:])
