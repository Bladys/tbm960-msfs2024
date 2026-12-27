exec(open("travail/pose_grains.py",encoding="utf-8").read().split('R("jeu.py"')[0])
R("verifie_jeu.py",[
('D = sys.argv[1] if len(sys.argv) > 1 else','D = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else'),
('    for d in sorted(os.listdir(z)) if os.path.isdir(z) else []:\n        g = os.path.join(z, d, "sortie", "mouvements.json")\n        if os.path.exists(os.path.join(D, "mouvements.json")): M = json.load(open(os.path.join(D, "mouvements.json"), encoding="utf-8")); break      # ceux de l\'export\n',
 '    if os.path.exists(os.path.join(D, "mouvements.json")): M = json.load(open(os.path.join(D, "mouvements.json"), encoding="utf-8"))      # ceux de l\'export\n    for d in sorted(os.listdir(z)) if not M and os.path.isdir(z) else []:\n        g = os.path.join(z, d, "sortie", "mouvements.json")\n'),
('dit(not mal, "%d positions','dit(not mal and n > 0, "%d positions'),
])
R("jeu.py",[('def dernier(X, base="CKP_COQUE", vise=430):','def dernier(X, base="CKP_COQUE", vise=300):')])
