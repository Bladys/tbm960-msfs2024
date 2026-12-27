# sur la carte d'essai : le facteur recalcule par ensemble.facteur, sur les levres du soufflet (meme mise a plat que preuve.png) -> nouvelle carte COMP d'essai de la console
import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"cockpit_d/socle"]; import ensemble as EN, os
EN.SORT=T+"refonte/retours_copie6/console/essai/ensemble"; os.makedirs(T+"refonte/retours_copie6/console/essai/tex",exist_ok=True)
EN.applique(T+"cockpit_d/zones/console/sortie/texture/CKP_CONSOLE_COMP.png","console",T+"refonte/retours_copie6/console/essai/tex/CKP_CONSOLE_COMP.png")
