# exam_tp.py <outil.py> [arguments] : lance un outil de l'examen (T/refonte/trains_helice) sur MON export, sans rien ecrire chez les autres
import sys, os, runpy
sys.dont_write_bytecode = True
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; EX = T + "refonte/trains_helice/"; ESSAI = os.environ.get("ESSAI_TP", T + "refonte/essais/train_principal_entier/projet/"); MOI = T + "refonte/train_principal/travail/examen/"; os.makedirs(MOI + "travail", exist_ok=True); os.chdir(MOI)
sys.path[:0] = [EX, T + "pause_2412/retour_2512"]
import composantes; composantes.P = ESSAI + "model/"
import scene; scene.P = ESSAI; scene.ICI = MOI
outil = sys.argv[1]; sys.argv = [outil] + sys.argv[2:]; runpy.run_path(outil if os.path.isabs(outil) else EX + outil, run_name="__main__")
