import sys
I = sys.argv[1] + "/"
def patch(f, R):
    b = open(I + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:80]); t = t.replace(a, c)
    open(I + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, "CRLF" if crlf else "LF")
patch("attached_objects_avion.cfg", [
    ("; Les quatre modeles ont la meme origine : le centre du plan de calage des pales, sur l'axe de l'helice.\n", "; Les cinq modeles ont la meme origine : le centre du plan de calage des pales, sur l'axe de l'helice.\n"),
    ("; Le plus simple : regler les trois valeurs a l'ecran avec l'option Live Edition de l'editeur, puis les recopier ici.\n",
     "; Le plus simple : regler les trois valeurs a l'ecran avec l'option Live Edition de l'editeur, puis les recopier ici.\n;\n"
     "; Axe de l'helice : sur l'avion, il est incline de 3 degres vers la droite et de 1 degre vers le bas. Ainsi ecrite, la section de l'helice la laisse droite.\n"
     "; Pour l'incliner : ajouter au modele exterieur de l'avion un noeud vide TBM960_AXE_HELICE (celui du paquet est dans common\\model, glTF :\n"
     ";   translation -0.0057153, -0.0019062, -1.1001663 ; rotation 0.00872355, -0.02617595, 0.00022843, 0.99961926), puis ecrire dans la section de l'helice\n"
     ";   attach_to_node=\"TBM960_AXE_HELICE\" et attach_offset=0,0,0\n"),
    ("; Livrees : ajouter a la section voulue\n;   texture=\"BLANC_NEUTRE\"   capot tout blanc, comme base de peinture     (sections du capot et du train)\n;   texture=\"CONE_POLI\"      cone d'helice poli au lieu du cone noir      (section de l'helice)",
     "; Fuselage. Ses portes suivent les points interactifs PorteCabine, PortePilote, CoffreAvant, IssueSecours et PriseParc de flight_model.cfg ;\n"
     "; ses feux et ses lampes demandent les circuits de systems.cfg. Les prendre dans le paquet : common\\config de Rays_TBM960_Nez.\n"
     "[SIM_ATTACHMENT.4]\nattachment_root=\"SimObjects/Airplanes/MonTBM960/attachments/MaSociete/TBM960_Fuselage/\"\nattachment_file=\"model/TBM960_FUSELAGE.xml\"\nattach_to_model=\"exterior\"\nattach_to_model_minsize=0\nattach_offset=0,0,-1.10\nalias=\"TBM960_FUSELAGE\"\n\n"
     "; Livrees : ajouter a la section voulue\n;   texture=\"BLANC_NEUTRE\"   tout blanc, comme base de peinture           (sections du capot, du train et du fuselage)\n;   texture=\"CONE_NOIR\"      cone d'helice noir satine au lieu du poli     (section de l'helice)\n;   texture=\"NOIR_INTEGRAL\"  tout l'avion en noir satine                    (sections du capot, du train, de l'helice et du fuselage)")])
patch("attached_objects_moteur.cfg", [
    ("; attach_to_model_minsize = 10 : LOD0 (70), LOD1 (36) et LOD2 (12) du moteur, les trois qui contiennent BOUCHON_HUILE [D]\n;   ATTACH_POINT_Oil_Dipstick, son enfant sans decalage, n'existe que dans le LOD0 : la jauge est donc accrochee au bouchon lui-meme\n",
     "; attach_to_model_minsize = 10 : LOD0 a LOD3 du moteur (100, 70, 36 et 13), les quatre qui contiennent BOUCHON_HUILE [D]\n;   ATTACH_POINT_Oil_Dipstick, son enfant sans decalage, n'existe pas dans le LOD3 : la jauge est donc accrochee au bouchon lui-meme\n")])
patch("engines_helice.cfg", [
    ("[PROPELLER]\n", "; Axe de traction, si l'helice est inclinee comme sur l'avion : dans [GENERALENGINEDATA], ThrustAnglesPitchHeading.0=-1.0, 3.0 (degres, bas puis droite)\n\n[PROPELLER]\n")])
patch("creer_les_attachments.cmd", [
    ("call :texture TBM960_Helice texture.CONE_POLI \"*\"\n", "call :texture TBM960_Helice texture.CONE_NOIR \"*\"\n"),
    ("echo Termine : %DST%\n",
     "call :modele  TBM960_Fuselage \"TBM960_FUSELAGE*\"\n"
     "call :texture TBM960_Fuselage texture \"TBM960_FUSELAGE_*\" \"TBM960_EMPENNAGE_*\" \"TBM960_OUVRANTS_*\" \"TBM960_CABINE_*\"\n"
     "call :texture TBM960_Fuselage texture \"TBM960_ETIQUETTES_*\" \"TBM960_HUBLOTS_*\"\n"
     "call :texture TBM960_Fuselage texture.BLANC_NEUTRE \"TBM960_FUSELAGE_*\" \"TBM960_EMPENNAGE_*\" \"TBM960_OUVRANTS_*\" \"TBM960_ETIQUETTES_*\" \"texture.cfg\"\n"
     "for %%M in (Helice Capot Train Fuselage) do call :texture TBM960_%%M texture.NOIR_INTEGRAL \"*\"\n"
     "set \"PAQ=%SRC%\\paquet\\PackageSources\\SimObjects\\Airplanes\\Rays_TBM960_Nez\\attachments\\Rays\\TBM960_Fuselage\"\n"
     "if exist \"%DST%\\TBM960_Fuselage\\config\\systems.cfg\" (\n"
     "  echo Deja present, laisse tel quel : TBM960_Fuselage\\config\\systems.cfg\n"
     ") else (\n"
     "  for %%D in (config effects panel) do robocopy \"%PAQ%\\%%D\" \"%DST%\\TBM960_Fuselage\\%%D\" /NFL /NDL /NJH /NJS /NP >nul\n"
     "  echo TBM960_Fuselage : feux et immatriculation copies\n"
     ")\n\necho Termine : %DST%\n")])
