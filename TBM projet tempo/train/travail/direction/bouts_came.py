"""Bout des bras de la came : cotes relues sur la vue de face (steer1_11) et de derriere (steer1_10) avec les cameras de pnp_came."""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction")
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from pnp_came import *
Z = np.load("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/pnp_came.npz"); f, pa, pb = float(Z["f"]), Z["pa"], Z["pb"]
P = lambda p, X: np.round(proj(p, f, np.array(X, float)), 1).tolist()
# points du repere de la piece : X, Y vers le dessous depuis le plan de dessous ?, Z vers l'avant
print("camera f", f)
for nom, X in (("coin avant bas bras +X (4.90,0,.05)", (4.90, 0, .05)), ("(4.90,0,0)", (4.90, 0, 0.0)), ("(4.80,0,.05)", (4.80, 0, .05)), ("(4.90,.28,.05)", (4.90, .28, .05)), ("coin arriere (4.90,0,-.5)", (4.90, 0, -.5)), ("(4.935,0,.05)", (4.935, 0, .05)), ("(4.935,0,-.24)", (4.935, 0, -.24)), ("-X (-4.90,0,-.2)", (-4.90, 0, -.2)), ("-X (-4.865,0,-.2)", (-4.865, 0, -.2)), ("-X (-4.90,0,-.5)", (-4.90, 0, -.5))):
    print(nom, "vue 11 (avant)", P(pb, [X])[0], " vue 10 (arriere)", P(pa, [X])[0])
