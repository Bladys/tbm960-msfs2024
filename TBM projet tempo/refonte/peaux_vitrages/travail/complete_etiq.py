import sys, os, shutil
a, b = sys.argv[1:3]
for f in os.listdir(a):
    if f.startswith("TBM960_ETIQUETTES_") and f.endswith(".png") and not os.path.exists(os.path.join(b, f)): shutil.copy2(os.path.join(a, f), os.path.join(b, f)); print("copie", f)
