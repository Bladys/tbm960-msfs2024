import sys; sys.path.insert(0,'..')
from donnees import *
for n in ('v3','v4','v5','v6'):
    try: d=lit(n)
    except Exception as e: print(n,e); continue
    k=[c for c in ('PLANE BANK DEGREES','AUTOPILOT FLIGHT DIRECTOR BANK','AILERON POSITION','RUDDER POSITION','INCIDENCE BETA','AIRSPEED INDICATED','PLANE HEADING DEGREES MAGNETIC','AUTOPILOT YAW DAMPER') if c in d]; print(n,k)
    for x in np.linspace(d['t'][0],d['t'][-1],12): print('%5.1f '%x,' '.join('%8.3f'%np.interp(x,d['t'],d[c]) for c in k))
