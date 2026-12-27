# -*- coding: utf-8 -*-
"""voir.py avec deux matieres de controle : zebre=1 (rayures de reflet : un pli se voit tout de suite), fil=1 (aretes du maillage). Memes options que voir.py ; marche aussi sur un module seul (mod_x.blend)."""
import os, sys
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "commun", "voir.py"); V = os.path.abspath(V); s = open(V, encoding="utf-8").read(); a = 'if Q.get("gris"):'
assert s.count(a) == 1
B = '''if Q.get("zebre") or Q.get("fil"):
    g = bpy.data.materials.new("ZEBRE"); g.use_nodes = True; nt = g.node_tree; nt.nodes.clear(); N_ = lambda t, **k: (lambda n: [setattr(n, x, y) for x, y in k.items()] and n or n)(nt.nodes.new("ShaderNode" + t)); out, em = N_("OutputMaterial"), N_("Emission"); nt.links.new(em.outputs[0], out.inputs[0])
    if Q.get("zebre"):
        tc, sx, ar, mu, si, gt = N_("TexCoord"), N_("SeparateXYZ"), N_("Math", operation="ARCSINE"), N_("Math", operation="MULTIPLY"), N_("Math", operation="SINE"), N_("Math", operation="GREATER_THAN"); mu.inputs[1].default_value = float(Q.get("pas", 90)); gt.inputs[1].default_value = 0.0
        nt.links.new(tc.outputs["Reflection"], sx.inputs[0]); nt.links.new(sx.outputs["Z"], ar.inputs[0]); nt.links.new(ar.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], si.inputs[0]); nt.links.new(si.outputs[0], gt.inputs[0]); col = gt.outputs[0]
    else:
        lw, mr = N_("LayerWeight"), N_("MapRange"); mr.inputs["To Min"].default_value = .85; mr.inputs["To Max"].default_value = .30; nt.links.new(lw.outputs["Facing"], mr.inputs[0]); col = mr.outputs[0]
    if Q.get("fil"):
        wf = N_("Wireframe"); wf.use_pixel_size = True; wf.inputs[0].default_value = 1.1; iv = N_("Math", operation="SUBTRACT"); iv.inputs[0].default_value = 1.0; m2 = N_("Math", operation="MULTIPLY"); nt.links.new(wf.outputs[0], iv.inputs[1]); nt.links.new(iv.outputs[0], m2.inputs[0]); nt.links.new(col, m2.inputs[1]); col = m2.outputs[0]
    nt.links.new(col, em.inputs[0])
    for o in PIECES:
        if not o.material_slots: o.data.materials.append(g)
        for s_ in o.material_slots: s_.material = g
'''
s = s.replace(a, B + a)
if any(x.startswith(("zebre=", "fil=")) for x in sys.argv): s = s.replace('SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"', 'SC.view_settings.view_transform = "Standard"').replace("SC.cycles.use_denoising = True", "SC.cycles.use_denoising = False")
if not any(x.startswith(("zebre=", "fil=", "gris=")) for x in sys.argv):
    RG = os.path.abspath(os.path.join(os.path.dirname(V), "..", "..", "outils", "regarde.py")); r = open(RG, encoding="utf-8").read(); i, j = r.index("PEINTES = ("), r.index("\ntoles()\n"); t = r[i:j].replace("os.path.abspath(__file__)", repr(RG))
    c = "pose(ETAT)\nTYPES = FA.VUES"; assert s.count(c) == 1; s = s.replace(c, "pose(ETAT)\nbase = lambda n: n[:-4] if len(n) > 4 and n[-4] == '.' and n[-3:].isdigit() else n\n" + t + "\ntoles()\nTYPES = FA.VUES")
if any(x.startswith("livree=") for x in sys.argv):                                  # livree=NOIR_INTEGRAL : les planches de texture.NOIR_INTEGRAL a la place de celles de texture
    c = 'SC.render.engine = "CYCLES"\n'; assert s.count(c) == 1; s = s.replace(c, """for i_ in bpy.data.images:
    f_ = bpy.path.abspath(i_.filepath) if i_.filepath else ""; g_ = os.path.join(os.path.dirname(os.path.dirname(f_)), "texture." + Q["livree"], os.path.basename(f_))
    if f_ and os.path.basename(os.path.dirname(f_)) == "texture" and os.path.exists(g_): i_.filepath = g_; i_.reload(); print("LIVREE", os.path.basename(g_))
""" + c)
if any(x.startswith("pixels=") for x in sys.argv):                                  # pixels=x,y;x,y : dit quelle piece, quelle matiere et quel point de H se trouvent sous ces pixels de l'image ; image=0 : sans la rendre
    c = "def vue(nom, centre, d, large, focale=None, ratio=None):"; assert s.count(c) == 1
    s = s.replace(c, """def pixels(W, H):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); m = cam.matrix_world; co = [Vector(v) for v in cam.data.view_frame(scene=SC)]; hd, bd, bg_, hg = co
    for p in Q["pixels"].split(";"):
        px, py = (float(t) for t in p.split(",")); u, v = px / W, py / H; haut = hg.lerp(hd, u); bas = bg_.lerp(bd, u); q = haut.lerp(bas, v); org = m.translation; dr = ((m @ q) - org).normalized(); vus = 0; o0 = org
        while vus < 3:
            ok, pt, n, i, ob, _ = SC.ray_cast(dg, o0, dr, distance=60.0)
            if not ok: print("PIXEL %6.0f %6.0f : rien" % (px, py)); break
            if not ob.hide_render:
                pl = ob.data.polygons[i] if i < len(ob.data.polygons) else None; mt = ob.material_slots[pl.material_index].material.name if pl and ob.material_slots else "?"; h = ob.matrix_world.inverted() @ pt if False else pt
                print("PIXEL %6.0f %6.0f : %-26s %-20s H (%.2f, %.2f, %.2f) n (%.2f, %.2f, %.2f) aire %.3f po2" % (px, py, ob.name, mt, h.x / IN, h.z / IN, -h.y / IN, n.x, n.z, -n.y, (pl.area / IN / IN) if pl else 0)); vus += 1
                if vus == 1 and Q.get("dessous") is None: break
            o0 = pt + dr * 2e-5


""" + c)
    c = 'def rend(f, W, H):\n'; assert s.count(c) == 1; s = s.replace(c, c + "    SC.render.resolution_x, SC.render.resolution_y = W, H; SC.render.resolution_percentage = 100; pixels(W, H)\n    if Q.get('image') == '0': return\n")
if any(x.startswith("lots=") for x in sys.argv):                                    # lots=repos,volet,pres : toutes les vues de vues_def.py dans un seul Blender ; une image deja faite apres le fichier .blend n'est pas refaite ; attend la fin d'un essai en jeu
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); PAUSE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "PAUSE_JEU"))
    s += """
import vues_def
CONTEXTE = [o for o in SC.objects if o.type == "MESH" and o not in PIECES and not o.hide_render]
for l_ in Q["lots"].split(","):
    for q_ in vues_def.LOTS[l_]:
        if "noms" in Q and q_["nom"] not in Q["noms"].split(","): continue
        f_ = os.path.join(OUT, q_["nom"] + ("" if COTE == "g" else "_aile_droite") + ".png")
        if os.path.exists(f_) and os.path.getmtime(f_) > os.path.getmtime(BL) and "refait" not in Q: print("DEJA", q_["nom"]); continue
        while os.path.exists(%r): time.sleep(5)
        pose(K.lit(q_.get("etat", "")))
        for o in CONTEXTE: o.hide_render = not q_.get("avion")
        c_, d_, g_ = TYPES[q_["type"]] if "type" in q_ else (q_["c"], q_["d"], q_["large"])
        vue(os.path.splitext(os.path.basename(f_))[0], c_, d_, g_, q_.get("focale"), q_.get("ratio"))
print("FIN lots", Q["lots"], time.strftime("%%H:%%M:%%S"))
""" % PAUSE
exec(compile(s, V, "exec"), {"__name__": "__main__", "__file__": V})
