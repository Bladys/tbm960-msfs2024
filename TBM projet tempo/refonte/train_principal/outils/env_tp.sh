# environnement du train principal : . env_tp.sh
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/atelier/env.sh" aile
export CO FD TR; Z="$R/train_principal"; ZP="$RP/train_principal"; ES="$R/essais/train_principal"; EP="$RP/essais/train_principal"; VTP="$Z/outils/vues_tp.py"; BASEB="$TR/projet/TBM960_AILES.blend"
export CACHE_FONTE="$R/essais/train_principal/fonte"      # maillages des fonderies deja calcules
libre() { "$PY" -X utf8 -B -c "
import ctypes
class E(ctypes.Structure): _fields_=[('a',ctypes.c_ulong),('b',ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in 'cdefghi']
e=E(); e.a=ctypes.sizeof(e); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(e)); print('%.1f Go libres, engagement %.1f Go' % (e.d/2**30, e.f/2**30))"; }
attend() { while [ -e "/h/TBM 980/TBM 960/TBM projet tempo/refonte/PAUSE_JEU" ]; do sleep 3; done; }      # pause demandee par le coordinateur : aucun calcul pendant ce temps
