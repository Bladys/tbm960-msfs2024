exec(open("travail/pose_grains.py",encoding="utf-8").read().split('R("jeu.py"')[0])
R("jeu.py",[('"baseColorFactor": [.01, .011, .013, .06]','"baseColorFactor": [.93, .95, .97, .04]')])
R("grains.py",[('FORCES = dict(CUIR=1.0, CUIR_PERFORE=1.0, GARNITURE=.9, MOQUETTE=1.0, CIEL=.8, PEINTURE=.8, COMPOSITE=1.0)      # refonte/avion/src/fuselage/jeux_fus.py, table DETAILS',
'''

def _forces():
    """Forces lues dans la table commune de la refonte (jeux_fus.DETAILS) : meme cuir dans la cabine et au poste, et grain_force.py verifie contre la meme table."""
    import ast; f = os.path.join(os.path.dirname(os.path.dirname(ICI)), "refonte", "avion", "src", "fuselage", "jeux_fus.py"); r = dict(CUIR=1.0, CUIR_PERFORE=1.0, GARNITURE=.9, MOQUETTE=1.0, CIEL=.8, PEINTURE=.8, COMPOSITE=1.0)
    try:
        n = next(x for x in ast.parse(open(f, encoding="utf-8").read()).body if isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") == "DETAILS"); r.update({k.arg: float(ast.literal_eval(k.value)[1]) for k in n.value.keywords})
    except Exception as e: print("table des grains illisible, valeurs du 25/12 gardees :", e)
    return r


FORCES = _forces()'''),
])
