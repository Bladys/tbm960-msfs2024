# -*- coding: utf-8 -*-
"""Niveaux de detail et export glTF pour MSFS 2024 : outils communs au train avant et au fuselage.

Un modele = une racine, des noeuds (vides) articules et leurs maillages. Les poses viennent d'une cinematique exterieure : chaque image est calculee, rien n'est
laisse a des contraintes, que le simulateur ne lit pas. Dans le glTF final, les noeuds portent le meme nom dans tous les niveaux et leur pose fixe est celle du repos."""
import sys, os, math, json, time
import bpy
import numpy as np
from mathutils import Matrix
import msfs
from niveaux import *
from signes import signes_continus
from geo import VERS_BLENDER

T0 = time.time()
A_ = np.array(VERS_BLENDER, float) @ np.diag([IN, IN, IN, 1.0]); AI = np.linalg.inv(A_)          # repere du nez en pouces -> Blender en metres


def vers_blender(M):
    """Deplacement decrit dans le repere du nez (pouces) -> le meme dans Blender (metres)."""
    return Matrix((A_ @ np.asarray(M, float) @ AI).tolist())


def repos(p, x=(1, 0, 0), z=(0, 0, 1)):
    """Repere de repos d'un noeud : origine p (pouces, repere du nez), axes orthonormes suivant z puis x (repere du nez)."""
    z = np.asarray(z, float) / np.linalg.norm(z); x = np.asarray(x, float) - np.dot(x, z) * z; x = x / np.linalg.norm(x); R = np.array(VERS_BLENDER, float)[:3, :3]; M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = R @ x, R @ np.cross(z, x), R @ z; M[:3, 3] = (A_ @ np.r_[np.asarray(p, float), 1])[:3]; return Matrix(M.tolist())


class Export:
    def __init__(self, projet, maitre, jeux, cache=None, sans=None):
        """jeux : lettre d'atlas -> taille en pixels ; sans : niveau -> debuts de nom des pieces abandonnees a partir de ce niveau."""
        msfs.active(); bpy.ops.wm.open_mainfile(filepath=os.path.join(projet, maitre)); self.projet, self.jeux, self.cache, self.sans = projet, jeux, cache, sans or {}
        self.SC = bpy.context.scene; self.SC.render.fps, self.SC.render.fps_base = 30, 1.0; self.SRC = {o.name: o for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons)}; self.TMP = bpy.data.collections.new("TMP"); self.SC.collection.children.link(self.TMP)
        self.IDS, self.REPOS, self.ACT, self.REPOS_LOCAL, self.bilan, self.abimes, self.modeles, self.VIS = {}, {}, {}, {}, [], 0, {}, {}; self.PPI, self.MASQUE = {}, {}; self.entier = False      # entier : le niveau 0 garde aussi ses faces cachees
        for l, t in jeux.items():
            objs = [o for o in self.SRC.values() if o["atlas"] == l]
            if objs:
                self.MASQUE[l] = Masque(objs, t); d = []
                for o in objs:
                    U, co, vi = uvs(o.data)[tris(o.data)] * t, lis(o.data.vertices, "co", 3) / IN, lis(o.data.loops, "vertex_index", 1, np.int32); P = co[vi[tris(o.data)]]; a3 = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); e, f = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; a2 = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]); d.append(math.sqrt(a2.sum() / max(a3.sum(), 1e-9)))
                self.PPI[l] = float(np.median(d))
        print("pieces : %d, definition %s px/in, %.0f s" % (len(self.SRC), {l: round(p) for l, p in self.PPI.items()}, time.time() - T0), flush=True)

    # -------------------------------------------------------------- faces cachees
    def visibilite(self, lots, rayons=40, portee=3.0):
        """lots : [(cibles, masques)] avec cibles et masques = [(nom, matrice Blender ou None)]. Une face vue dans un seul lot est gardee ; piece absente : gardee entiere."""
        sign = "e1_%d_%.4f_%s" % (sum(len(o.data.polygons) for o in self.SRC.values()), sum(float(lis(o.data.vertices, "co", 3).astype(float).sum()) for o in self.SRC.values()), len(lots)); fc = os.path.join(self.cache, "visibles_%s.npz" % os.path.basename(self.cache.rstrip("/\\"))) if self.cache else None
        if fc and os.path.exists(fc):
            z = np.load(fc)
            if str(z["signature"]) == sign:
                self.VIS = {n: z[n] for n in z.files if n != "signature"}
        if not self.VIS:
            I = Matrix(); V = {}
            for c, m in lots:
                v = visibles([(self.SRC[n], M or I) for n, M in c], [(self.SRC[n], M or I) for n, M in m], rayons, portee)
                for n, g in v.items():
                    V[n] = V[n] | g if n in V else g
            self.VIS = V
            if PART:
                os.makedirs(self.cache, exist_ok=True); np.savez_compressed(fc[:-4] + "_%d.npz" % PART[0], signature=sign, **V); print("PART", PART, flush=True); os._exit(0)
            if fc:
                os.makedirs(self.cache, exist_ok=True); np.savez_compressed(fc, signature=sign, **V)
        for n, o in self.SRC.items():
            self.VIS.setdefault(n, np.ones(len(o.data.polygons), bool))
        print("faces cachees retirees : %d sur %d, %.0f s" % (sum((~v).sum() for v in self.VIS.values()), sum(len(v) for v in self.VIS.values()), time.time() - T0), flush=True)

    # -------------------------------------------------------------- pieces simplifiees
    def sorte(self, me):
        if "sorte" not in me.attributes:
            return np.zeros(len(me.polygons), np.int32)
        a = np.zeros(len(me.polygons), np.int32); me.attributes["sorte"].data.foreach_get("value", a); return a

    def partie(self, nom, garde):
        me = self.SRC[nom].data.copy(); n = bpy.data.objects.new("t_" + nom, me); self.TMP.objects.link(n)
        if self.SRC[nom].get("normales") == "champ" and not garde.all():                    # normales calculees : gardees telles quelles au bord des faces retirees
            a = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", a); me.attributes.new("nrm", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", a); garde_faces(me, garde)
            if len(me.polygons):
                a = np.zeros(len(me.loops) * 3, np.float32); me.attributes["nrm"].data.foreach_get("vector", a); me.normals_split_custom_set(a.reshape(-1, 3).tolist())
            me.attributes.remove(me.attributes["nrm"]); return n
        garde_faces(me, garde); return n

    def morceau(self, nom, q, niv):
        """Une piece au niveau q. Les plaques gardent leurs faces, un peu decollees au loin ; le reste est allege puis ses UV sont controlees.
        Reglages propres a une piece : part<q> (part de triangles gardee au moins), petit<q> et surface<q> (morceaux abandonnes), niv (premier niveau sans elle), coutures (niveaux, par exemple "12",
        ou ses ilots de texture sont separes avant l'allegement)."""
        o = self.SRC[nom]; l = o["atlas"]; n = self.partie(nom, np.ones(len(o.data.polygons), bool) if self.entier and not q else self.VIS[nom]); me = n.data
        if not q:
            return [n]
        plat = int(o.get("loin", 0)); dernier = plat or int(o.get("niv", 0))      # loin = 4 : etiquette gardee entiere aux niveaux 0 a 3
        if dernier and q >= dernier and dernier < 5:
            return []
        if dernier < 5 and not plat:
            sans_petits(me, float(o.get("petit%d" % q, niv["petit"][q])), float(o.get("surface%d" % q, niv["surface"][q])))
        so = self.sorte(me); out = []
        for k in np.unique(so):
            x = bpy.data.objects.new("t_" + nom, me.copy()); self.TMP.objects.link(x); garde_faces(x.data, so == k); out.append(x)
            if k == 1 or plat:
                if q > 1:
                    c, nn = lis(x.data.vertices, "co", 3), lis(x.data.vertices, "normal", 3); c += nn * .10 * IN; x.data.vertices.foreach_set("co", c.ravel()); x.data.update()
                continue
            simplifie(x, min(1.0, max(niv["mini"][q] * float(o.get("garde", 1.0)), float(o.get("part%d" % q, 0)), (arete_moyenne(x.data) / niv["arete"][q]) ** 2)), coutures=str(q) in str(o.get("coutures", "")))
            if l in self.MASQUE and len(x.data.polygons):
                self.abimes += self.MASQUE[l].repare(x.data, self.PPI[l])
        return out

    # -------------------------------------------------------------- noeuds
    def modele(self, nom, q, taille=.3):
        """Ouvre le niveau q du modele : rend sa collection et sa racine."""
        self.SUF = "" if q == 0 else "_L%d" % q; coll = bpy.data.collections.new("%s_LOD%d" % (nom, q)); self.SC.collection.children.link(coll); self.bilan.append(dict(modele=nom, niveau=q)); self.abimes = 0; self.modeles.setdefault(nom, 0); return coll, self.vide(nom, coll, taille=taille)

    def vide(self, nom, coll, parent=None, repos_=None, taille=.12):
        e = bpy.data.objects.new(nom + self.SUF, None); e.empty_display_size = taille; e.empty_display_type = "ARROWS"; coll.objects.link(e); self.IDS[e.name] = nom; e.rotation_mode = "QUATERNION"; W = repos_ or (self.REPOS[parent.name].copy() if parent else Matrix())
        if parent:
            e.parent = parent; e.matrix_parent_inverse = Matrix(); L = self.REPOS[parent.name].inverted() @ W
        else:
            L = W
        e.location, e.rotation_quaternion = L.translation, L.to_quaternion(); self.REPOS[e.name] = W; self.REPOS_LOCAL[self.SUF, nom] = L; return e

    def groupe(self, noms, nom, coll, parent, q, niv, prets=()):
        """Fusionne des pieces (et des maillages deja prets) dans un noeud enfant de parent, sans transformation propre."""
        noms = [n for n in noms if q < int(self.SRC[n].get("loin", 0)) or not any(n.startswith(x) for k in range(1, q + 1) for x in self.sans.get(k, ()))]; o, t = assemble([x for n in noms for x in self.morceau(n, q, niv)] + list(prets), nom + self.SUF, coll, parent, self.REPOS[parent.name].inverted())
        for x in list(self.TMP.objects):
            bpy.data.objects.remove(x)
        if o:
            self.IDS[o.name] = nom; self.REPOS_LOCAL[self.SUF, nom] = Matrix(); self.bilan[-1][nom] = t
            if q == 0:
                print("   %-26s %6d triangles" % (nom, t), flush=True)
        return o

    def anime(self, o, action, cles):
        """cles : [(image, matrice locale)] ; interpolation lineaire, signe des quaternions continu."""
        a = self.ACT.get(action) or bpy.data.actions.new(action + "_X"); self.ACT[action] = a; o.animation_data_create(); o.animation_data.action = a; der = None
        for i, M in cles:
            o.location = M.translation; qn = M.to_quaternion()
            if der is not None and der.dot(qn) < 0:
                qn.negate()
            o.rotation_quaternion = qn; der = qn; o.keyframe_insert("location", frame=i); o.keyframe_insert("rotation_quaternion", frame=i)
        from squelette import courbes
        for c in courbes(a):
            for k in c.keyframe_points:
                k.interpolation = "LINEAR"

    def total(self):
        print("%s LOD%d : %d triangles, %d UV repares, %.0f s" % (self.bilan[-1]["modele"], self.bilan[-1]["niveau"], sum(v for k, v in self.bilan[-1].items() if k not in ("modele", "niveau")), self.abimes, time.time() - T0), flush=True)

    # -------------------------------------------------------------- fichier propre, export, noms
    def termine(self, seuils, blend, images=400):
        """seuils : modele -> hauteurs a l'ecran en %."""
        import comportements
        for o in list(bpy.data.objects):
            if o.name not in self.IDS:
                bpy.data.objects.remove(o)
        for m in bpy.data.materials:                                                 # feux : vraie luminance, en candelas par metre carre [D] page Exterior Lights
            if "luminance" in m: m.msfs_emissive_scale = m["luminance"]; del m["luminance"]
        prefixes = tuple(m + "_LOD" for m in self.modeles)
        for c in list(bpy.data.collections):
            if not c.name.startswith(prefixes):
                bpy.data.collections.remove(c)
        for a in list(bpy.data.actions):
            if a not in self.ACT.values():
                bpy.data.actions.remove(a)
        for n, a in self.ACT.items():
            a.name = n
        for o in bpy.data.objects:
            o.msfs_override_unique_id = True; o.msfs_unique_id = self.IDS[o.name]
            for b in (o.data.bones if o.type == "ARMATURE" else ()):
                b.msfs_override_unique_id = True; b.msfs_unique_id = b.name
        SC = self.SC; bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); SC.frame_start, SC.frame_end = 0, images; SC.frame_set(0); MODEL = os.path.join(self.projet, "model"); os.makedirs(MODEL, exist_ok=True)
        from io_scene_gltf2_msfs_2024.io.exp import lod_groups as LG, export_settings as ES, pre_export, multi_export_mode
        ES.init_setting_presets(SC); SC.msfs_export_mode = "COLLECTIONS"; LG.reload_lod_groups(SC)
        for g in LG.get_scene_lod_groups(SC):
            s = next((v for k, v in seuils.items() if g.name.startswith(k)), None); g.enabled = s is not None
            if s:
                g.folder_path = MODEL; g.generate_xml = True
                for i, l in enumerate(g.lods):
                    l.enabled = True; l.lod_value = s[i]
            print("groupe", g.name, bool(s), [l.name for l in g.lods])
        bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(self.projet, blend), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()
        bpy.context.view_layer.update(); POSE0 = {o.name: np.array(o.matrix_world) for o in bpy.data.objects if o.type == "ARMATURE"}      # place des squelettes a l'image 0 : celle d'un pere mobile peut differer du repos
        # l'exporteur du SDK simplifie les materiaux en memoire : le fichier est enregistre avant l'export, jamais apres
        try:
            mode = next((m for m in multi_export_mode.ExportMode if "COLLECTION" in str(m).upper()), None); print("controle avant export :", pre_export.pre_export_check(mode, None))
        except Exception as e:
            print("controle avant export impossible :", repr(e))
        print("export", bpy.ops.msfs2024.multi_export_gltf(export_mode="COLLECTIONS", called_in_subprocess=True))
        json.dump(self.bilan, open(os.path.join(MODEL, "bilan_triangles_%s.json" % "_".join(m.split("_")[-1].lower() for m in self.modeles)), "w"), indent=1); ZY = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float)
        for n in sorted(os.listdir(MODEL)):
            if n.endswith(".gltf") and n.startswith(prefixes):
                p = os.path.join(MODEL, n); g = json.load(open(p, encoding="utf-8")); q = n[:-5].rsplit("_LOD", 1)[1]; suf = "" if q == "0" else "_L" + q; mobiles = {c["target"]["node"] for a in g.get("animations", []) for c in a["channels"]}
                for i, k in enumerate(g["nodes"]):
                    k["name"] = k.get("extensions", {}).get("ASOBO_unique_id", {}).get("id", k.get("name"))
                    if i in mobiles and (suf, k["name"]) in self.REPOS_LOCAL:                                  # pose fixe du fichier : le repos, pas la premiere image de l'animation
                        L = Matrix((ZY @ np.array(self.REPOS_LOCAL[suf, k["name"]]) @ ZY.T).tolist()); qn = L.to_quaternion(); k["translation"] = [round(float(x), 7) for x in L.translation]; k["rotation"] = [round(float(x), 7) for x in (qn.x, qn.y, qn.z, qn.w)]
                pere = {c: i for i, k in enumerate(g["nodes"]) for c in k.get("children", [])}
                for i, k in enumerate(g["nodes"]):                                  # matrices de liaison : l'exporteur les prend a l'image 0 ; les ramener au repos
                    A0 = POSE0.get(g["nodes"][pere[i]]["name"] + suf) if "skin" in k and i in pere else None
                    if A0 is not None and np.abs(A0 - np.eye(4)).max() > 1e-6:
                        ac = g["accessors"][g["skins"][k["skin"]]["inverseBindMatrices"]]; bv = g["bufferViews"][ac["bufferView"]]; pos = bv.get("byteOffset", 0) + ac.get("byteOffset", 0); pb = p[:-5] + ".bin"; D = bytearray(open(pb, "rb").read()); IB = np.frombuffer(bytes(D[pos:pos + 64 * ac["count"]]), np.float32).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float) @ (ZY @ A0 @ ZY.T); D[pos:pos + 64 * ac["count"]] = IB.transpose(0, 2, 1).astype(np.float32).tobytes(); open(pb, "wb").write(D); print("liaison ramenee au repos :", k["name"])
                json.dump(g, open(p, "w", encoding="utf-8"), indent=1); print(n, os.path.getsize(p[:-5] + ".bin") // 1024, "Ko, %d rotations remises en signe continu" % signes_continus(p), [a["name"] for a in g.get("animations", [])])
        comportements.inscrit(MODEL, tuple(self.modeles)); print("export termine en %.0f s" % (time.time() - T0))
