# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, __file__.replace("\\", "/").rsplit("ed_", 1)[0])
from edite import edite
edite("pieces_train_trappes.py", [
    ("for a in ((-52.4, -56.5, -60.2, -62.6) if c > 0 else (-51.0, -57.0))]", "for a in (-52.4, -56.5, -60.2, -62.6)]"),
])
