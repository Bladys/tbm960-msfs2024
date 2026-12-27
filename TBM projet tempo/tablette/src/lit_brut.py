import pickle, sys
import numpy as np
D = pickle.load(open(sys.argv[1], "rb")); np.set_printoptions(precision=4, suppress=True)
print("REPERES")
for k, r in D["reperes"].items(): M = np.array(r["monde"]); print("%-36s parent %-34s t %s\n%s" % (k, r["parent"], M[:3, 3], M[:3, :3]))
G = {}
def racine(n):
    while n in D["objets"] or n in D["reperes"]:
        if n in D["reperes"]: return n
        n = D["objets"][n]["parent"]
    return n
for k, o in D["objets"].items():
    M = np.array(o["monde"]); V = np.array(o["normal"]["v"]) @ M[:3, :3].T + M[:3, 3]; g = racine(o["parent"]); a = G.setdefault(g, [np.full(3, 9.), np.full(3, -9.), 0, 0]); a[0] = np.minimum(a[0], V.min(0)); a[1] = np.maximum(a[1], V.max(0)); a[2] += 1; a[3] += sum(len(f) - 2 for f in o["normal"]["f"])
print("GROUPES (repere Blender du monde, metres)")
for g, a in G.items(): print("%-36s %3d pieces %6d tri  %s .. %s" % (g, a[2], a[3], a[0], a[1]))
print("MATIERES")
for k, m in D["matieres"].items(): print("%-30s" % k, np.array(m["couleur"][:3]), "m %.2f r %.3f" % (m["metal"], m["rugosite"]), "emission", np.array(m["emission"][:3]), m["force"], "vernis", m["vernis"], len(m["noeuds"]))
print("PIECES CLEFS")
for k in ("Display | Black glass (off)", "Glass bezel", "Back  •  satin panel", "Frame  •  260 × 180", "Power  |  button", "Volume  |  +", "USB-C  |  port", "Camera • ring", "M_Upper_Shell", "M_Upper_Vacuum_skirt", "M_Lower_Vacuum_skirt", "M_Base | friction ball", "M_Cradle | friction ball", "M_Beam | mark", "M_Beam | faceplate", "M_Lock | seven-lobe handle", "M_Tray | foundation", "M_Front | brand", "M_Grip | curved claw", "M_Grip | curved claw.001", "M_Release | toggle", "M_Upper_Lock_handle", "M_Arm | split casting"):
    o = D["objets"][k]; M = np.array(o["monde"]); V = np.array(o["normal"]["v"]) @ M[:3, :3].T + M[:3, 3]; print("%-32s %s .. %s" % (k, V.min(0), V.max(0)))
