# -*- coding: utf-8 -*-
"""Garnitures hautes et plafond : passe de relief de la planche C (cabine_parois), entre la cuisson et la peinture.
       <python avec numpy, scipy, Pillow> relief_parois.py <dossier de travail>
Meme passe que celle des meubles (relief_base.py = copie de cabine_meubles/src/relief_meubles.py) : ondulations lentes de la garniture tendue a la main, bien visibles en lumiere rasante sur Daher 18 et N960MR 04 ; presque pas de rides ; petits plis de tension le long des surpiqures et des bords roules.
Lignes : coutures.json, ecrit par lignes_parois.py. La passe se relance autant de fois qu'on veut."""
import os, sys
sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import relief_base as R
R.ICI = ICI; R.SF = os.environ.get("SF_RELIEF") or os.path.normpath(os.path.join(ICI, "..", "..", "avion", "src", "fuselage"))
R.CUIRS = ("zp_sable",); R.ONDES, R.RIDES, R.PLIS, R.TENDU, R.REMBOURRE = 2.0, .55, 1.0, .7, .7
R.COUTURE = dict(point=(.20, .90, .11, 9.0, 11.0), bord=(0.0, .80, .070, 12.0, 16.0))
if __name__ == "__main__": R.relief(sys.argv[1], os.environ.get("PLANCHE", "parois"))
