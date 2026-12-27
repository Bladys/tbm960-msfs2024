# ajoute l'option envers= a regarde2.py (une seule fois) : endroit gris, envers magenta, et le nom des pieces dont l'envers se voit
f = "refonte/escalier_coffre/outils/regarde2.py"; s = open(f, encoding="utf-8").read(); assert "def rendu(" not in s
n = s.count("bpy.ops.render.render(write_still=True)"); s = s.replace("bpy.ops.render.render(write_still=True)", "rendu()"); print("rendus remplaces", n)
bloc = '''
MIENS = {o.name for o in bpy.data.objects if o.type == "MESH"}                   # pieces du fichier essaye (le contexte n'est pas encore charge)


def rendu():
    """rendu ordinaire ; avec envers=1 (ou envers=NOM_,NOM_) : compte les pixels qui montrent l'envers d'une face de ces pieces (le jeu ne l'affiche pas) et nomme les pieces."""
    if "envers" not in O: bpy.ops.render.render(write_still=True); return
    import numpy as np, collections
    pre = () if O["envers"] == "1" else tuple(O["envers"].split(","))
    if "ENVERS" not in bpy.data.materials:
        for nom in ("ENVERS", "AUTOUR"):
            m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); so = t.nodes.new("ShaderNodeOutputMaterial"); lw = t.nodes.new("ShaderNodeLayerWeight"); ma = t.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = -.6; ma.inputs[2].default_value = .8 if nom == "ENVERS" else .30
            e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (.75, .78, .72, 1) if nom == "ENVERS" else (.35, .45, .6, 1); t.links.new(lw.outputs["Facing"], ma.inputs[0]); t.links.new(ma.outputs[0], e.inputs[1])
            if nom == "ENVERS":
                g = t.nodes.new("ShaderNodeNewGeometry"); r = t.nodes.new("ShaderNodeEmission"); r.inputs[0].default_value = (1, 0, 1, 1); r.inputs[1].default_value = 1; x = t.nodes.new("ShaderNodeMixShader"); t.links.new(g.outputs["Backfacing"], x.inputs[0]); t.links.new(e.outputs[0], x.inputs[1]); t.links.new(r.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], so.inputs[0])
            else: t.links.new(e.outputs[0], so.inputs[0])
        SC.view_settings.view_transform = "Standard"; SC.view_settings.exposure = 0; SC.cycles.use_denoising = False
        for o in SC.objects:
            if o.type != "MESH": continue
            m = bpy.data.materials["ENVERS" if o.name in MIENS and (not pre or o.name.startswith(pre)) else "AUTOUR"]
            if not o.material_slots: o.data.materials.append(m)
            for k in o.material_slots: k.link = "OBJECT"; k.material = m
    bpy.ops.render.render(write_still=True)
    I = bpy.data.images.load(SC.render.filepath, check_existing=False); w, h = I.size; P = np.array(I.pixels[:], np.float32).reshape(h, w, -1); bpy.data.images.remove(I)
    M = (P[..., 0] > .55) & (P[..., 2] > .55) & (P[..., 1] < .30); Y, X = np.nonzero(M); garde = {o: o.hide_viewport for o in SC.objects}
    for o in SC.objects: o.hide_viewport = o.hide_render
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); C = collections.defaultdict(list); V = cam.data.view_frame(scene=SC); hd, bd, bg_, hg = V; W3 = cam.matrix_world; R3 = W3.to_3x3()
    for i in (np.random.default_rng(1).choice(len(X), min(len(X), 400), replace=False) if len(X) else ()):
        p = bg_ + (bd - bg_) * ((X[i] + .5) / w) + (hg - bg_) * ((Y[i] + .5) / h); ok, q, n_, _, o, _ = SC.ray_cast(dg, W3.translation, (R3 @ p).normalized()); C[o.name if ok else "?"].append([round(float(v) / IN, 1) for v in (q.x, q.z, -q.y)] if ok else None)
    for o, v in garde.items(): o.hide_viewport = v
    print("ENVERS %s : %.3f %% de l'image, %d pixels ; %s" % (os.path.basename(SC.render.filepath), 100 * M.mean(), len(X), ", ".join("%s %d%% vers %s" % (k, round(100 * len(v) / max(1, min(len(X), 400))), v[0]) for k, v in sorted(C.items(), key=lambda t: -len(t[1]))[:8])), flush=True)


'''
rep = "groupe(list(bpy.data.objects))\n"; assert s.count(rep) == 1; s = s.replace(rep, bloc + rep); open(f, "w", encoding="utf-8", newline="\n").write(s)
g = "refonte/escalier_coffre/outils/vues.sh"; t = open(g, encoding="utf-8").read(); assert "$PLUS" not in t; t = t.replace('taille=$TA "${CTX[@]}" 2>&1 | grep -E "^image|Error|Traceback"', 'taille=$TA "${CTX[@]}" $PLUS 2>&1 | grep -E "^image|^ENVERS|Error|Traceback"').replace('taille=$TA 2>&1 | grep -E "^image|Error|Traceback"', 'taille=$TA $PLUS 2>&1 | grep -E "^image|^ENVERS|Error|Traceback"'); assert t.count("$PLUS") == 2; open(g, "w", encoding="utf-8", newline="\n").write(t); print("vues.sh : PLUS")
