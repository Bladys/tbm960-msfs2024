W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
def patch(f, R):
    b = open(W + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, c)
    open(W + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
patch("src/assembler.py", [
    ('''for m in list(bpy.data.materials):                                                         # materiaux communs a deux fichiers
    if m.name[-4:-3] == "." and m.name[:-4] in bpy.data.materials: m.user_remap(bpy.data.materials[m.name[:-4]]); bpy.data.materials.remove(m)
''', '''def images(m):
    return sorted({n.image.name.split(".")[0] for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}) if m.node_tree else []


for m in list(bpy.data.materials):                                                         # materiaux communs a deux fichiers ; de meme nom mais d'images differentes (LIGHTS du phare, LIGHTS des lampes du fuselage) : deux materiaux, sans toucher aux modeles exportes
    if m.name[-4:-3] == "." and m.name[:-4] in bpy.data.materials:
        g = bpy.data.materials[m.name[:-4]]
        if images(m) == images(g): m.user_remap(g); bpy.data.materials.remove(m)
        else: m.name = m.name[:-4] + "_FUSELAGE"
''')])
patch("patch_avion.py", [
    ("; Blanc, comme sur les avions photographies a fond sombre ; l'inclinaison des lettres est donnee par la surface du modele\n",
     "; Blanc, comme sur les avions photographies a fond sombre ; l'inclinaison des lettres est donnee par la surface du modele\n; TBM960_IMMAT_COULEUR : parametre dynamique ; valeur ordinaire ici et dans attached_objects.cfg du preset, noire dans liveries/Rays/Blanc_Neutre/livery.cfg [D] pages Modular SimObject Merging (Panel Folder) et livery.cfg\n"),
    ("[VPainting01]\nsize_mm = 2048,512\n", "[DynamicParameters]\nparam.0 = \"TBM960_IMMAT_COULEUR,white\"\n\n[VPainting01]\nsize_mm = 2048,512\n"),
    ("font_style=bold&font_color=white, 0, 0, 2048, 512", "font_style=bold&font_color=[TBM960_IMMAT_COULEUR], 0, 0, 2048, 512")])
