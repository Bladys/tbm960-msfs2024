# -*- coding: utf-8 -*-
from PIL import Image
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from post_zoom import crop
S = "../photos/images/05a_tableau_droit_en_vol.png"
crop(S, 790, 215, 980, 645, 3, "z/post_d1.png"); crop(S, 120, 590, 820, 647, 2, "z/post_d2.png")
