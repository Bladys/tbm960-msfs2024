import sys, types
from unittest.mock import MagicMock
R='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'
sys.dont_write_bytecode=True; sys.path[:0]=[R+'commun',R+'aile']
for m in ('bpy','bmesh','mathutils','mathutils.bvhtree','mathutils.geometry'): sys.modules[m]=MagicMock()
import os; os.environ.setdefault('FAMILLE','aile')
import pieces_aile_jambe as J, numpy as np
np.set_printoptions(precision=3,suppress=True)
print('VT',J.VT,'BF',J.BF,'H0',J.H0,'DU',J.DU,'DS',J.DS,'D',J.D,'AV',J.AV,'AR',J.AR,'KU',J.KU,'U0',J.U0,'HF',J.HF,'mil(3.1)',J.mil(3.1), 'X_PIED',J.X_PIED)
