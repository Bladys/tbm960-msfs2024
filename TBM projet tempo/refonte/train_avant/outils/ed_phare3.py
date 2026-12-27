# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, __file__.rsplit("ed_", 1)[0])
from edite import edite
edite("pieces_train_phare.py", [
    ('        if dessus: T = P(xc, yc); face([g_[-1], G[-1], T, C[-1]], clair); face([C[-1], T, D[-1], d_[-1]], clair)',
     '        if dessus: T = P(xc, yc); face([g_[-1], G[-1], T, C[-1]], vif); face([C[-1], T, D[-1], d_[-1]], vif)          # les deux bords clairs d\'une pointe dessinent le « V » que montre la photo'),
    ('16, clair, ferme=True, seuil=80, fins=[gris, vif, clair, vif, clair, clair])', '16, clair, ferme=True, seuil=80, fins=[gris, vif, vif, vif, clair, clair])'),
])
edite("patine.py", [
    ('    for f in ("rouge_brique", "rouge_vif"): rayures(',
     '    m = F.est("phare_facette")                                      # reflets internes des optiques : fines stries verticales brisees, claires sur fond sombre [P] 06_qu84w6\n'
     '    if m.any(): q = br(F, m, (.030, .30, .30), 3, 62); F.teinte(m * marche(q, .30, 1.25) * .90, (.600, .630, .670), .10); F.teinte(m * marche(br(F, m, (.05, .22, .22), 2, 63), 1.1, 1.8) * .35, (.520, .440, .330), .10)\n'
     '    for f in ("rouge_brique", "rouge_vif"): rayures('),
])
