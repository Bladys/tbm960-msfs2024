# exporter.py : pieces dont toutes les faces restent (FA.FACES_GARDEES) : petits bouts qu'aucun des points de vue ne trouve, mais que l'on voit d'un endroit precis
R = [
('''FINES = tuple(getattr(FA, "VUES_FINES", ()))                                     # debuts de nom : grands triangles testes tous les 4,5 mm
''',
 '''FINES = tuple(getattr(FA, "VUES_FINES", ()))                                     # debuts de nom : grands triangles testes tous les 4,5 mm
GARDEES = tuple(getattr(FA, "FACES_GARDEES", ()))                                # debuts de nom : aucune face retiree
'''),
('''        if o["atlas"] in "VLEHN": E.VIS[n] = np.ones(len(o.data.polygons), bool)
''',
 '''        if o["atlas"] in "VLEHN" or (GARDEES and n.startswith(GARDEES)): E.VIS[n] = np.ones(len(o.data.polygons), bool)
'''),
]
