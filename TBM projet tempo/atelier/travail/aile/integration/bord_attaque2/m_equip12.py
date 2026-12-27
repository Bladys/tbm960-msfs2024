M = [
 ('    """remonte la pose d\'une vis jusqu\'à la surface maillée de la pièce p qui la porte : la coque allégée s\'écarte de .01 in de la forme exacte et boucherait le creux de la vis"""',
  '    """remonte la pose d\'une vis jusqu\'à la surface maillée de l\'objet p (coque de c.coule, déjà en mètres et axes de Blender) qui la porte : la coque allégée s\'écarte de .01 in de la forme exacte et boucherait le creux de la vis"""'),
 ('b = BVHTree.FromPolygons([tuple(map(float, v)) for v in p.v], p.f); h = []', 'b = BVHTree.FromPolygons([(v.co.x / .0254, v.co.z / .0254, -v.co.y / .0254) for v in p.data.vertices], [tuple(f.vertices) for f in p.data.polygons]); h = []'),
]
