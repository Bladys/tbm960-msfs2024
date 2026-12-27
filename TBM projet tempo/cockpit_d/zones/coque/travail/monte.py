# -*- coding: utf-8 -*-
"""monte.py (dans Blender) : relit nappes.npz et construit les objets BAS et HAUT. import monte ; monte.charge() ; monte.objets("HAUT")"""
import sys, json, os
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); sys.dont_write_bytecode = True
import bpy, numpy as np
from atelier import *
import matieres as MA, rendu as RE, repere as R
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/"; W = Z + "travail/"
FIN = dict(creme="garniture_creme", beige="garniture_beige", noir="noir_satin", noir_mat="noir_mat", casquette="similicuir_noir", joint="caoutchouc", alu="alu_satine", chrome="chrome", rouge="rouge_vif", jaune="etiquette_jaune", blanc="coque_blanc", provisoire="coque_provisoire", vert_repere="coque_vert", beige_ar="garniture_beige")
MA.ajoute("coque_blanc", (222, 221, 216), .42, vc=.03, sale=.12, libelle="blanc satine (cadran, levier d'extincteur)"); MA.ajoute("coque_vert", (38, 168, 74), .45, vc=.02, sale=.05, libelle="vert des reperes de verrouillage"); MA.ajoute("coque_provisoire", (176, 164, 146), .70, vc=.04, sale=.10, libelle="volume provisoire de la cabine")
def charge(f=W + "nappes.npz"):
    with np.load(f) as z: d = {k: z[k] for k in z.files}
    return d, json.loads(bytes(d["info"]).decode())
def mat(n): n = FIN.get(n, n); return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def B_(P): P = np.asarray(P, float); return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1) * .0254
def maille_(nom, V, Q, M, noms, soude_=1e-6):
    """maille en metres ; quadrangles degeneres ramenes a des triangles ; sommets confondus soudes"""
    V = B_(V); k = np.round(V / max(soude_, 1e-9)).astype(np.int64); _, i0, r = np.unique(k, axis=0, return_index=True, return_inverse=True); r = r.ravel(); V = V[i0]; Q = r[Q]; F, m, src = [], [], []
    for j, (q, c) in enumerate(zip(Q.tolist(), M.tolist())):
        u = [a for i, a in enumerate(q) if a != q[i - 1]]
        if len(set(u)) < 3 or len(set(u)) != len(u): continue      # un sommet repete dans une face fait tomber Blender dans les normales (25/12, 15 h 54)
        F.append(u); m.append(c); src.append(j)
    me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], F); [me.materials.append(mat(n)) for n in noms]; me.polygons.foreach_set("material_index", np.array(m, np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update(); return me, src
def assemble(d, I, cle, noeud=None, filtre=None):
    """par noeud : sommets, quadrangles, matieres reunis"""
    N = {}
    for k, n in enumerate(I):
        if "%d_%s_v" % (k, cle) not in d or (noeud and n["noeud"] != noeud) or (filtre and not filtre(n)): continue
        a = N.setdefault(n["noeud"], dict(V=[], Q=[], M=[], noms=[], nv=0)); v, q, m = (d["%d_%s_%s" % (k, cle, c)] for c in "vqm"); t = []
        for f in n["fin"]:
            if f not in a["noms"]: a["noms"].append(f)
            t.append(a["noms"].index(f))
        a["V"].append(v); a["Q"].append(q + a["nv"]); a["M"].append(np.array(t or [0], np.int32)[m]); a["nv"] += len(v)
    return {k: (np.concatenate(a["V"]), np.concatenate(a["Q"]), np.concatenate(a["M"]), a["noms"]) for k, a in N.items()}
def lisse(O):
    """normales communes a toutes les nappes (normales.py), puis aretes vives notees d'apres elles"""
    import normales; normales.pose(O); return O
def objets(d, I, cle="b", ou="BAS", suffixe="", angle=35.0, filtre=None, norm=True):
    o = []
    for n, (V, Q, M, noms) in assemble(d, I, cle, filtre=filtre).items():
        me, _ = maille_(n + suffixe, V, Q, M, noms, 2e-6); me.set_sharp_from_angle(angle=math.radians(62 if n.startswith(("COQ_",)) else angle)); x = bpy.data.objects.new(n + suffixe, me); coll(ou).objects.link(x); o.append(x)
    return lisse(o) if norm else o
def miroirs(d, I): return [n for n in I if n["sym"]]
def vitre_simple(teinte=(20, 22, 24), force=.42):
    """vitre teintee pour nos images : melange constant, sans reflexion totale sur la face arriere"""
    m = bpy.data.materials.get("CKP_VERRE")
    if not m: return
    A = MA.Arbre(m); g = A.N("ShaderNodeBsdfPrincipled"); g.inputs["Base Color"].default_value = (*MA.lin(teinte), 1); g.inputs["Roughness"].default_value = .08; t = A.N("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (1 - force, 1 - force, 1 - force * .95, 1); x = A.N("ShaderNodeMixShader"); x.inputs[0].default_value = .06; A.L(t.outputs[0], x.inputs[1]); A.L(g.outputs[0], x.inputs[2]); s = A.N("ShaderNodeOutputMaterial"); s.name = "SORTIE"; A.L(x.outputs[0], s.inputs[0])
