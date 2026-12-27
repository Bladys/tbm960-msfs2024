# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
C = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/atelier/cales/"
remplace(C + "cotes_cales.py", [
 ('fine=((-60.0, .66), (-40.0, .79), (-14.0, .995), (14.0, .995), (40.0, .79))', 'fine=((-60.0, .66), (-32.0, .86), (0.0, 1.025), (32.0, .86))'),
 ('PAS_ANNEAU = dict(fine=.106, ', 'PAS_ANNEAU = dict(fine=.172, '),
])
remplace(C + "pieces_cales_blocs.py", [
 ('p = revolution([(e, .42), (.012, .42), (0, .432), (0, r - .02), (.02, r), (e, r)], 28, "acier_galva")', 'p = revolution([(.02, .42), (0, .432), (0, r - .02), (.02, r), (e, r)], 24, "acier_galva")'),
])
