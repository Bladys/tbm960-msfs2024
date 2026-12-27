# -*- coding: utf-8 -*-
"""Images de présentation : mêmes vues, mêmes états et mêmes options que commun/voir.py, dans un studio clair (sol, ombres douces, ciel pâle) comme les images du modèle fourni.
À lancer sur le fichier texturé à plat (outils/a_plat.py). Options en plus : sol=0 (sans sol), clarte=0.35 (exposition), ciel=.8, force=1 ;
appareil=photo,fourni,fourni_ar : exactement le cadrage des images de référence (appareils retrouvés par le calcul, refs/appareils/cam_<nom>.npz), images REF_<nom>.png.
    blender --background --python studio.py -- <fichier.blend> <dossier> vues=PHOTO,FOURNI taille=1600 ech=200 ..."""
import sys, os
COMMUN = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "commun")); sys.path.insert(0, COMMUN); f = os.path.join(COMMUN, "voir.py"); t = open(f, encoding="utf-8").read()
STUDIO = '''
def lumiere(centre, d, large):
    """studio : grande boîte à lumière en haut à gauche de la caméra, appoint à droite, contre-jour ; toutes au-dessus du sol"""
    c = VB3 @ Vector(centre) * IN; f_ = VB3 @ Vector(d); f_.z = 0; f_ = f_.normalized() if f_.length > 1e-3 else Vector((0, -1, 0)); x = Vector((0, 0, 1)).cross(f_); R = max(large, 24) * IN * 1.7; F_ = float(Q.get("force", 1))
    for l, (px, pz, pf, en, t_) in zip(LU, ((-1.0, 1.5, .9, 1.0, 1.5), (1.6, 1.0, .4, .40, 1.4), (.5, 1.5, -1.3, .75, 1.1))): v = x * px + Vector((0, 0, pz)) + f_ * pf; l.location = c + v * R; l.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); l.data.size = t_ * R; l.data.energy = 21 * en * R * R * F_


SC.view_settings.exposure = float(Q.get("clarte", .35)); bg.inputs[1].default_value = float(Q.get("ciel", .8))
if Q.get("sol", "1") != "0":
    me_ = bpy.data.meshes.new("SOL_STUDIO"); me_.from_pydata([(-40, -40, -.0008), (40, -40, -.0008), (40, 40, -.0008), (-40, 40, -.0008)], [], [(0, 1, 2, 3)]); so_ = bpy.data.objects.new("SOL_STUDIO", me_); SC.collection.objects.link(so_); ms_ = bpy.data.materials.new("SOL_STUDIO"); ms_.use_nodes = True; b_ = next(n for n in ms_.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b_.inputs["Base Color"].default_value = (.50, .53, .57, 1); b_.inputs["Roughness"].default_value = .55; me_.materials.append(ms_)
'''
APPAREIL = '''
for v in [v for v in Q.get("appareil", "").split(",") if v]:
    z = np.load(os.path.join(chemin.DOSSIER, "refs", "appareils", "cam_%s.npz" % v)); R_, C_, (w_, h_), (dx, dy) = z["R"], z["C"], z["taille"], z["decalage"]; m_ = VB @ np.stack([R_[0], -R_[1], -R_[2]], 1); M_ = np.eye(4); M_[:3, :3], M_[:3, 3] = m_, VB @ C_ / 1000.0
    cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = float(z["f"]) / w_ * 36; cam.data.shift_x, cam.data.shift_y = -float(dx) / w_, float(dy) / w_; cam.data.type = "PERSP"; cam.matrix_world = Matrix(M_.tolist()); ce = np.array([0, 15.5, 0]); d_ = C_ / 25.4 - ce; W = int(Q.get("taille", 1100)); lumiere(tuple(ce), tuple(d_ / np.linalg.norm(d_)), 62); rend(os.path.join(OUT, "REF_%s.png" % v), W, int(W * h_ / w_))
'''
t += APPAREIL
for a, b in (("e[0].position, e[0].color = 0, (.17, .165, .16, 1); e[1].position, e[1].color = 1, (1.1, 1.14, 1.2, 1); q = e.new(.47); q.color = (.24, .23, .22, 1); q = e.new(.54); q.color = (.52, .55, .58, 1);", "e[0].position, e[0].color = 0, (.42, .44, .47, 1); e[1].position, e[1].color = 1, (1.05, 1.10, 1.18, 1); q = e.new(.50); q.color = (.62, .66, .72, 1);"), ("\npose(ETAT)\nTYPES = FA.VUES\n", STUDIO + "\npose(ETAT)\nTYPES = FA.VUES\n")): assert t.count(a) == 1, a[:60]; t = t.replace(a, b)
exec(compile(t, f, "exec"), dict(__name__="__main__", __file__=f))
