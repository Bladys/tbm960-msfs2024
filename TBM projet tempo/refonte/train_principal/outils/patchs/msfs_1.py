# -*- coding: utf-8 -*-
# msfs.py : une planche declaree dans famille.py mais pas encore peinte (PUITS_PRINCIPAL au premier essai) donne une matiere unie au lieu d'arreter la finition
R = [
('''        if os.path.exists(os.path.join(tex, J(n)[0])): M[l] = materiau(P + n, "msfs_standard", tex, *J(n))
''',
'''        if os.path.exists(os.path.join(tex, J(n)[0])): M[l] = materiau(P + n, "msfs_standard", tex, *J(n))
        else: M[l] = uni(P + n, (.55, .55, .54), .45, 0.0, 1.0); print("planche %s pas encore peinte : matiere unie" % n)      # un essai partiel aboutit quand meme ; la livraison peint toutes les planches
'''),
]
