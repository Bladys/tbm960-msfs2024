# -*- coding: utf-8 -*-
"""Ajoute la livree toute noire (texture.NOIR_INTEGRAL) partout ou la blanche est faite ou employee. Remplacement exact ou arret ; relançable : un fichier deja fait est saute.
python pose_livree.py <dossier avion>"""
import os, sys
A = sys.argv[1]


def patch(f, R, marque="NOIR_INTEGRAL"):
    p = os.path.join(A, f); s = open(p, encoding="utf-8", newline="").read(); crlf = "\r\n" in s; s = s.replace("\r\n", "\n")
    if marque in s: print("deja fait", f); return
    for a, b in R:
        assert s.count(a) == 1, (f, s.count(a), a[:110]); s = s.replace(a, b)
    open(p, "w", encoding="utf-8", newline="").write(s.replace("\n", "\r\n") if crlf else s); print("fait", f)


SATIN = "satin=((.0125, .0125, .0132), .31, 0), jaune="                             # meme noir satine que le cone (CONE_NOIR de cotes.py)
patch("src/peindre_moteur.py", [
    ("tracee en pouces d'apres la photo officielle ; variante texture.BLANC_NEUTRE.\"\"\"", "tracee en pouces d'apres la photo officielle ; variantes texture.BLANC_NEUTRE et texture.NOIR_INTEGRAL (noir satine, echappements compris).\"\"\""),
    ("os.path.basename(os.path.normpath(SORTIE)) + \".BLANC_NEUTRE\")\n", "os.path.basename(os.path.normpath(SORTIE)) + \".BLANC_NEUTRE\"); NOIR = BLANC.replace(\".BLANC_NEUTRE\", \".NOIR_INTEGRAL\")\n"),
    (", jaune=(", ", " + SATIN + "("),
    ("    def sort(couches, dossier, avec_normale, clair=False):\n        cc, oo = c.copy(), orm.copy(); ", "    def sort(couches, dossier, avec_normale, clair=False, tuyaux=None):\n        cc, oo = c.copy(), orm.copy(); cc[e], oo[e, 1], oo[e, 2] = (cc[e], oo[e, 1], oo[e, 2]) if tuyaux is None else tuyaux; "),
    ("    sort([(\"blanc\", None)], BLANC, False, True)\n", "    sort([(\"blanc\", None)], BLANC, False, True)\n    sort([(\"satin\", None)], NOIR, False, tuyaux=((.0140, .0138, .0136), .40, 0))      # avion noir : echappements peints en noir [M photo]\n"),
    ("write(\"[fltsim]\\nfallback.1=..\\\\%s\\n\" % os.path.basename(os.path.normpath(SORTIE)))", "write(\"[fltsim]\\nfallback.1=..\\\\%s\\n\" % os.path.basename(os.path.normpath(SORTIE))); open(os.path.join(NOIR, \"texture.cfg\"), \"w\", encoding=\"utf-8\", newline=\"\\n\").write(\"[fltsim]\\nfallback.1=..\\\\%s\\n\" % os.path.basename(os.path.normpath(SORTIE)))")])
patch("src/fuselage/peindre_moteur.py", [(", jaune=(", ", " + SATIN + "(")], "satin=")
patch("src/peindre_train.py", [
    ("la variante texture.BLANC_NEUTRE la rend blanche, comme le capot.", "la variante texture.BLANC_NEUTRE la rend blanche, comme le capot, et texture.NOIR_INTEGRAL noir satine."),
    (" + \".BLANC_NEUTRE\")\n", " + \".BLANC_NEUTRE\"); NOIR = BLANC.replace(\".BLANC_NEUTRE\", \".NOIR_INTEGRAL\")\n"),
    ("        c, orm = compose(\"blanc\"); ecris(srgb(c), sortie, \"ALBD\", BLANC, fond); ecris(comp(ao, orm), sortie, \"COMP\", BLANC, fond)\n",
     "        for teinte, dossier in ((\"blanc\", BLANC), (\"satin\", NOIR)): c, orm = compose(teinte); ecris(srgb(c), sortie, \"ALBD\", dossier, fond); ecris(comp(ao, orm), sortie, \"COMP\", dossier, fond)\n")])
patch("src/fuselage/peindre_fus.py", [
    ("La variante texture.BLANC_NEUTRE est toute blanche.", "La variante texture.BLANC_NEUTRE est toute blanche, texture.NOIR_INTEGRAL toute en noir satine."),
    ("os.path.basename(os.path.normpath(SORTIE)) + \".BLANC_NEUTRE\"); ORDRE", "os.path.basename(os.path.normpath(SORTIE)) + \".BLANC_NEUTRE\"); NOIR = BLANC.replace(\".BLANC_NEUTRE\", \".NOIR_INTEGRAL\"); ORDRE"),
    ("                if variante == \"blanc\":\n                    q = PEINTURE[\"blanc\"]; C", "                if variante != \"deco\":\n                    q = PEINTURE[variante]; C"),
    ("            c, orm = compose(\"blanc\"); ecris(srgb(c), sortie, \"ALBD\", BLANC, fond); ecris(demi_comp(comp(ao, orm)[fond], pe[fond]), sortie, \"COMP\", BLANC)\n",
     "            for teinte, dossier in ((\"blanc\", BLANC), (\"satin\", NOIR)): c, orm = compose(teinte); ecris(srgb(c), sortie, \"ALBD\", dossier, fond); ecris(demi_comp(comp(ao, orm)[fond], pe[fond]), sortie, \"COMP\", dossier)\n"),
    ("    os.makedirs(BLANC, exist_ok=True); open(os.path.join(BLANC, \"texture.cfg\"), \"w\", encoding=\"utf-8\", newline=\"\\n\").write(\"[fltsim]\\nfallback.1=..\\\\%s\\n\" % os.path.basename(os.path.normpath(SORTIE))); print(\"peinture terminee\")",
     "    for d in (BLANC, NOIR): os.makedirs(d, exist_ok=True); open(os.path.join(d, \"texture.cfg\"), \"w\", encoding=\"utf-8\", newline=\"\\n\").write(\"[fltsim]\\nfallback.1=..\\\\%s\\n\" % os.path.basename(os.path.normpath(SORTIE)))\n"
     "    for j in (\"CONE\", \"HELICE\"):                                                    # cone noir et pales : les memes images que la variante du cone noir\n"
     "        for q in (\"ALBD\", \"COMP\"):\n"
     "            f = os.path.join(BLANC.replace(\".BLANC_NEUTRE\", \".CONE_NOIR\"), \"TBM960_%s_%s.png\" % (j, q))\n"
     "            for g in (f, f + \".xml\"): shutil.copy2(g, NOIR) if os.path.exists(g) else print(\"   manque\", g)\n"
     "    print(\"peinture terminee\")"),
    ("import sys, os, json, time\n", "import sys, os, json, time, shutil\n")])
patch("src/fuselage/etiquettes_fus.py", [
    ("XML = \"<BitmapConfiguration>", "BLANCHIR = (\"pp_turn_to_open\",)                                                                    # texte noir pose a meme la peinture : clair dans la livree toute noire\nXML = \"<BitmapConfiguration>"),
    ("+ \".BLANC_NEUTRE\")); json.dump(", "+ \".BLANC_NEUTRE\")); b = a.copy()\n"
     "    for n in BLANCHIR: x, y, w, h = R[n]; b[y - 3:y + h + 3, x - 3:x + w + 3, :3] = (232, 232, 228)\n"
     "    range_image(b, os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + \".NOIR_INTEGRAL\")); json.dump("),
    ("def immatriculation(texte=\"TBM960\"):\n", "def vitres():\n"
     "    \"\"\"teinte des hublots : une petite image unie, pour qu'une livree puisse la changer. Bleu sombre comme sur F-HAHF ; claire sur l'avion noir [M photos].\"\"\"\n"
     "    for dossier, c in ((SORTIE, (39, 66, 118, 115)), (os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + \".NOIR_INTEGRAL\"), (226, 233, 231, 20))):\n"
     "        f = os.path.join(dossier, \"TBM960_HUBLOTS_ALBD.png\"); Image.new(\"RGBA\", (64, 64), c).save(f); open(f + \".xml\", \"w\", encoding=\"utf-8\", newline=\"\\n\").write(XML)\n\n\n"
     "def immatriculation(texte=\"TBM960\"):\n"),
    ("      # noire sur l'avion blanc, comme le demande livery.cfg\n", "      # noire sur l'avion blanc, comme le demande livery.cfg\n"
     "    noir = os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + \".NOIR_INTEGRAL\"); v = np.full((16, 64, 4), 255, np.uint8); v[..., 3] = 0; q[..., :3] = 255      # place vide : transparente\n"
     "    for d, im, n in ((SORTIE, v, \"_DERIVE\"), (noir, v, \"\"), (noir, q, \"_DERIVE\")): Image.fromarray(im).save(os.path.join(d, \"TBM960_IMMATRICULATION%s_APERCU_ALBD.png\" % n))      # avion noir : sur la derive au lieu des flancs\n"),
    ("principal(); immatriculation()", "principal(); immatriculation(); vitres()")])
patch("src/fuselage/msfs.py", [
    ("    m = bpy.data.materials.get(\"Registration_Number\") or bpy.data.materials.new(\"Registration_Number\")                # texte ecrit par le simulateur : panel.cfg du module, [VPainting01]\n",
     "    for lettre, nom, image_ in ((\"I\", \"Registration_Number\", \"TBM960_IMMATRICULATION_APERCU_ALBD.png\"), (\"J\", \"Registration_Number_Derive\", \"TBM960_IMMATRICULATION_DERIVE_APERCU_ALBD.png\")): M[lettre] = immatricule(nom, os.path.join(tex, image_), image)      # texte ecrit par le simulateur : panel.cfg du module, [VPainting01] pour les flancs, [VPainting02] pour la derive de la livree NOIR_INTEGRAL\n"),
    ("    if not m.node_tree: m.use_nodes = True\n    m.msfs_material_type = \"msfs_decal\"; m.msfs_base_color_factor = (1.0, 1.0, 1.0, 1.0); m.msfs_alpha_mode = \"BLEND\"; m.msfs_roughness_factor = .10; m.msfs_metallic_factor = 0.0\n"
     "    for k, v in dict(msfs_normal_blend_factor=0.0, msfs_occlusion_blend_factor=0.0, msfs_emissive_blend_factor=0.0, msfs_no_cast_shadow=True).items():\n"
     "        if hasattr(m, k): setattr(m, k, v)\n"
     "    a = os.path.join(tex, \"TBM960_IMMATRICULATION_APERCU_ALBD.png\"); b = next((n for n in m.node_tree.nodes if n.type == \"BSDF_PRINCIPLED\"), None)\n"
     "    if os.path.exists(a) and b:                                                    # apercu dans Blender seulement : l'exportateur lit les proprietes msfs_, pas ces noeuds\n"
     "        t = m.node_tree.nodes.new(\"ShaderNodeTexImage\"); t.image = image(a, True); m.node_tree.links.new(t.outputs[\"Color\"], b.inputs[\"Base Color\"]); m.node_tree.links.new(t.outputs[\"Alpha\"], b.inputs[\"Alpha\"]); b.inputs[\"Roughness\"].default_value = .10\n"
     "    M[\"I\"] = m\n", ""),
    ("m.msfs_receive_rain = True; m.msfs_no_cast_shadow = True; M[cle] = m\n",
     "m.msfs_receive_rain = True; m.msfs_no_cast_shadow = True; M[cle] = m\n"
     "        a = os.path.join(tex, nom + \"_ALBD.png\")\n"
     "        if os.path.exists(a): m.msfs_base_color_texture = image(a, True); m.msfs_base_color_factor = (1.0, 1.0, 1.0, 1.0)      # hublots : teinte dans une image, qu'une livree remplace\n")])
s = open(os.path.join(A, "src/fuselage/msfs.py"), encoding="utf-8", newline="").read()
if "def immatricule(" not in s:
    nl = "\r\n" if "\r\n" in s else "\n"; k = s.index("def ", s.index("\nimport")) if "\nimport" in s else s.index("def "); d = ('def immatricule(nom, apercu, image):\n    """film ou le simulateur ecrit l\'immatriculation."""\n    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)\n    if not m.node_tree: m.use_nodes = True\n'
        '    m.msfs_material_type = "msfs_decal"; m.msfs_base_color_factor = (1.0, 1.0, 1.0, 1.0); m.msfs_alpha_mode = "BLEND"; m.msfs_roughness_factor = .10; m.msfs_metallic_factor = 0.0\n'
        '    for k, v in dict(msfs_normal_blend_factor=0.0, msfs_occlusion_blend_factor=0.0, msfs_emissive_blend_factor=0.0, msfs_no_cast_shadow=True).items():\n        if hasattr(m, k): setattr(m, k, v)\n'
        '    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)\n    if os.path.exists(apercu) and b:                                               # apercu dans Blender seulement : l\'exportateur lit les proprietes msfs_, pas ces noeuds\n'
        '        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = image(apercu, True); m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"]); m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = .10\n    return m\n\n\n')
    open(os.path.join(A, "src/fuselage/msfs.py"), "w", encoding="utf-8", newline="").write(s[:k] + d.replace("\n", nl) + s[k:]); print("fait immatricule()")
patch("src/fuselage/cuire_fus.py", [("o.get(\"atlas\") in (\"E\", \"I\")", "o.get(\"atlas\") in (\"E\", \"I\", \"J\")")], "\"J\"")
patch("src/fuselage/verifier_export_fus.py", [
    ("    for n in (\"IMMAT_G\", \"IMMAT_D\"):                                              # surfaces de l'immatriculation : noeud, materiau et UV a elles\n",
     "    for n in (\"IMMAT_G\", \"IMMAT_D\", \"IMMAT_DERIVE_G\", \"IMMAT_DERIVE_D\", \"IMMAT_GOUVERNE_G\", \"IMMAT_GOUVERNE_D\"):      # surfaces de l'immatriculation : noeud, materiau et UV a elles ; NOIR_INTEGRAL emploie celles de la derive\n"),
    ("m[\"name\"] == \"Registration_Number\" and", "m[\"name\"] == (\"Registration_Number\" if len(n) < 8 else \"Registration_Number_Derive\") and"),
    ("and np.abs(uv.min(0)).max() < .01 and np.abs(uv.max(0) - 1).max() < .01,", "and (np.abs(uv.min(0)).max() < .01 and np.abs(uv.max(0) - 1).max() < .01 if len(n) < 8 else uv.min() > .05 and uv.max() < .95),")])
patch("src/visionneur_donnees.py", [
    ("L=\"Z\")\n", "L=\"Z\", J=\"j\")      # j : immatriculation de la derive, livree NOIR_INTEGRAL\n"), ("\"ABQDCEILV\".index", "\"ABQDCEIJLV\".index"), ("if o[\"atlas\"] in \"EI\" else", "if o[\"atlas\"] in \"EIJ\" else")])
patch("src/visionneur.py", [
    ("i2=(\"texture.BLANC_NEUTRE\", \"TBM960_IMMATRICULATION_APERCU\", 1024, 256, \"i\"))\n",
     "i2=(\"texture.BLANC_NEUTRE\", \"TBM960_IMMATRICULATION_APERCU\", 1024, 256, \"i\"), j=(\"texture\", \"TBM960_IMMATRICULATION_DERIVE_APERCU\", 1024, 256, None))\n"
     "for l, b in ((\"K3\", \"K\"), (\"S3\", \"S\"), (\"a3\", \"a\"), (\"b3\", \"b\"), (\"q3\", \"q\"), (\"d3\", \"d\")): JEUX[l] = (\"texture.NOIR_INTEGRAL\", JEUX[b][1], 1024, 1024, b)\n"
     "JEUX.update(e3=(\"texture.NOIR_INTEGRAL\", \"TBM960_ETIQUETTES\", 2048, 256, \"e\"), i3=(\"texture.NOIR_INTEGRAL\", \"TBM960_IMMATRICULATION_APERCU\", 1024, 256, None), j3=(\"texture.NOIR_INTEGRAL\", \"TBM960_IMMATRICULATION_DERIVE_APERCU\", 1024, 256, None))      # i3, j3 : leur transparence change avec la livree\n"),
    ("if l[0] in \"ei\":", "if l[0] in \"eij\":"),
    ("meta[\"blanc\"] = {k: v for k, v in {\"K\": \"B\", \"S\": \"W\", \"a\": \"a2\", \"b\": \"b2\", \"q\": \"q2\", \"d\": \"d2\", \"e\": \"e2\", \"i\": \"i2\"}.items() if v in JEUX}",
     "meta[\"livrees\"] = [{}, {k: v for k, v in {\"K\": \"B\", \"S\": \"W\", \"a\": \"a2\", \"b\": \"b2\", \"q\": \"q2\", \"d\": \"d2\", \"e\": \"e2\", \"i\": \"i2\"}.items() if v in JEUX}, {**{k: k + \"3\" for k in \"KSabqdeij\" if k + \"3\" in JEUX}, \"C\": \"P\", \"VH\": \"V\"}]")])
patch("src/visionneur_modele.html", [
    ("<div class=\"duo\" data-pour=\"ensemble capot\" role=\"group\" aria-label=\"Peinture\"><button data-livree=\"0\" aria-pressed=\"true\">Livrée 960</button><button data-livree=\"1\" aria-pressed=\"false\">Blanc neutre</button></div>",
     "<div class=\"duo trois\" data-pour=\"ensemble capot\" role=\"group\" aria-label=\"Peinture\"><button data-livree=\"0\" aria-pressed=\"true\">Livrée 960</button><button data-livree=\"1\" aria-pressed=\"false\">Blanc</button><button data-livree=\"2\" aria-pressed=\"false\" title=\"NOIR_INTEGRAL : noir satiné\">Tout noir</button></div>"),
    (".duo button:first-child{border-radius:4px 0 0 4px}", ".duo.trois{grid-template-columns:1.25fr 1fr 1.15fr}.duo.trois button{padding:0 8px}\n.duo button:first-child{border-radius:4px 0 0 4px}"),
    ("    const t = tex[p.a === \"V\" && p.n.startsWith(\"VITRE_HUBLOT\") ? \"VH\" : p.a === \"C\" && opt.poli ? \"P\" : opt.livree && tex[META.blanc[p.a]] ? META.blanc[p.a] : p.a];",
     "    const a_ = p.a === \"V\" && p.n.startsWith(\"VITRE_HUBLOT\") ? \"VH\" : p.a, l_ = META.livrees[opt.livree][a_], t = tex[l_ && tex[l_] ? l_ : a_ === \"C\" && opt.poli ? \"P\" : a_];"),
    ("p.a === \"G\" || p.a === \"e\" || p.a === \"i\";", "p.a === \"G\" || p.a === \"e\" || p.a === \"i\" || p.a === \"j\";")])
patch("src/rendre_avion.py", [
    ("CLAIR, FONCE = verre(\"VITRE_RENDU\", (.93, .955, .95)), verre(\"HUBLOT_RENDU\", (.66, .71, .80))\n",
     "CLAIR, FONCE = verre(\"VITRE_RENDU\", (.93, .955, .95)), verre(\"HUBLOT_RENDU\", (.66, .71, .80))\nif \"NOIR_INTEGRAL\" in Q.get(\"livree\", \"\"): FONCE = CLAIR      # l'avion noir a des hublots clairs\n")])
patch("src/paquet.py", [("\"Cone_Noir\": \"texture.CONE_NOIR\"}", "\"Cone_Noir\": \"texture.CONE_NOIR\", \"Noir_Integral\": \"texture.NOIR_INTEGRAL\"}")])
patch("vignettes_avion.py", [("(\"noir\", \"texture.CONE_NOIR\")):", "(\"noir\", \"texture.CONE_NOIR\"), (\"integral\", \"texture.NOIR_INTEGRAL\")):")])
patch("reduire_vignettes_avion.py", [("          os.path.join(AV, \"liveries\", \"Rays\", \"Cone_Noir\"): \"noir\"}", "          os.path.join(AV, \"liveries\", \"Rays\", \"Cone_Noir\"): \"noir\",\n          os.path.join(AV, \"liveries\", \"Rays\", \"Noir_Integral\"): \"integral\"}")], "Noir_Integral")
patch("maj_integration.py", [
    ("\\n;   texture=\\\"CONE_NOIR\\\"      cone d'helice noir satine au lieu du poli     (section de l'helice)\")])", "\\n;   texture=\\\"CONE_NOIR\\\"      cone d'helice noir satine au lieu du poli     (section de l'helice)\\n;   texture=\\\"NOIR_INTEGRAL\\\"  tout l'avion en noir satine                    (sections du capot, du train, de l'helice et du fuselage)\")])"),
    ("     \"set \\\"PAQ=", "     \"for %%M in (Helice Capot Train Fuselage) do call :texture TBM960_%%M texture.NOIR_INTEGRAL \\\"*\\\"\\n\"\n     \"set \\\"PAQ=")])
patch("livrer_avion.sh", [
    ("mkdir -p \"$D/texture.CONE_NOIR\"; cp -p \"$J/texture.CONE_NOIR\"/* \"$D/texture.CONE_NOIR/\"\n", "for d in texture.CONE_NOIR texture.NOIR_INTEGRAL; do mkdir -p \"$D/$d\"; cp -p \"$J/$d\"/* \"$D/$d/\"; done\n")])
patch("patch_avion.py", [
    ("param.0 = \"TBM960_IMMAT_COULEUR,white\"\n", "param.0 = \"TBM960_IMMAT_COULEUR,white\"\nparam.1 = \"TBM960_IMMAT_DERIVE_COULEUR,transparent\"\nparam.2 = \"TBM960_IMMAT_DERIVE_ECHELLE,0.001\"\n"),
    ("&font_color=[TBM960_IMMAT_COULEUR], 0, 0, 2048, 512\n\"\"\")", "&font_color=[TBM960_IMMAT_COULEUR], 0, 0, 2048, 512\n\n"
     "; pied de derive : place employee par la seule livree Noir_Integral ; ailleurs le texte y est transparent et reduit a rien [E] pas encore essaye dans le simulateur\n"
     "[VPainting02]\nsize_mm = 2048,512\ntexture = Registration_Number_Derive\nlocation = exterior\n"
     "painting00 = Registration/Registration.html?font_style=bold&font_color=[TBM960_IMMAT_DERIVE_COULEUR]&font_scale=[TBM960_IMMAT_DERIVE_ECHELLE], 0, 0, 2048, 512\n\"\"\")"),
    ("vpainting_parameter.0=\"TBM960_IMMAT_COULEUR,white\"\n", "vpainting_parameter.0=\"TBM960_IMMAT_COULEUR,white\"\nvpainting_parameter.1=\"TBM960_IMMAT_DERIVE_COULEUR,transparent\"\nvpainting_parameter.2=\"TBM960_IMMAT_DERIVE_ECHELLE,0.001\"\n"),
    ("for l, L in ((\"Blanc_Neutre\", \"Fuselage Capot Train Helice Moteur\"), (\"Cone_Noir\", \"Helice Fuselage Capot Train Moteur\")):\n",
     "# livree toute noire, d'apres la photo envoyee par le proprietaire : immatriculation blanche au pied de la derive, rien sur les flancs\n"
     "ecris(\"liveries/Rays/Noir_Integral/livery.cfg\", \"\"\"; Livree facultative : avion tout en noir satine, cone, echappements et pales compris (texture.NOIR_INTEGRAL), hublots clairs\n\n[Version]\nmajor = 1\nminor = 1\n\n[General]\nname = \"Noir intégral\"\n\n"
     "[Panel_DynamicParameters]\n; [D] immatriculation blanche au pied de la derive ; celle des flancs est transparente\nparam.0 = \"TBM960_IMMAT_COULEUR,transparent\"\nparam.1 = \"TBM960_IMMAT_DERIVE_COULEUR,white\"\nparam.2 = \"TBM960_IMMAT_DERIVE_ECHELLE,1\"\n\n"
     "[Specialization]\n; [D] vide : aucune restriction\ndressing_codes = \"\"\n\"\"\")\n"
     "for l, L in ((\"Blanc_Neutre\", \"Fuselage Capot Train Helice Moteur\"), (\"Cone_Noir\", \"Helice Fuselage Capot Train Moteur\"), (\"Noir_Integral\", \"Fuselage Capot Train Helice Moteur\")):\n")])
print("LIVREE POSEE")
