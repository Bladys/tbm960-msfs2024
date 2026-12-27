"""releve (lecture seule) des reglages de suivi des avions installes : ordres de grandeur"""
import os,re,sys
sys.stdout.reconfigure(encoding='utf-8')
K=('autopilot_version','use_no_default_bank','use_no_default_pitch','default_bank_mode','default_pitch_mode','alt_mode_slot_index','pitch_pid_reset_mode','roll_pid_reset_mode','pitch_pid_max_I_accumulation','roll_pid_max_I_accumulation','pitch_use_elevator_only','max_pitch','max_pitch_velocity_lo_alt','max_pitch_acceleration','max_bank_velocity','max_bank_acceleration','yaw_damper_gain','yaw_damper_rudder_gain','auto_disengage_with_pilot_input','min_feet_for_ap')
F=('elevator_trim_effectiveness','elevator_trim_up_limit','elevator_up_limit','pitch_moment_delta_trim','pitch_moment_delta_elevator','pitch_moment_pitch_damping','pitch_gyro_stability','pitch_stability','elevator_maxangle_scalar','elevator_elasticity_table','aileron_elasticity_table','empty_weight_pitch_MOI','empty_weight_roll_MOI','empty_weight','fly_by_wire','roll_moment_delta_aileron','roll_moment_roll_damping','aileron_effectiveness','elevator_effectiveness')
def lit(p,sec=None):
    d={};s=''
    for l in open(p,encoding='utf-8',errors='replace'):
        l=l.split(';')[0].strip()
        if l.startswith('['): s=l.strip('[]').upper()
        elif '=' in l and (sec is None or s==sec): a,b=l.split('=',1); d[a.strip().lower()]=re.sub(r'\s+','',b)
    return d
for r in sys.argv[1:]:
    for b,_,f in os.walk(r):
        f={x.lower():x for x in f}
        if 'systems.cfg' in f and 'ai.cfg' in f:
            s=lit(os.path.join(b,f['systems.cfg']),'AUTOPILOT'); a=lit(os.path.join(b,f['ai.cfg']),'STICKANDRUDDER')
            if not a and not s: continue
            print('##',b.replace('\\','/')[-90:]); print('  pitchPID',a.get('pitchpid'),' rollPID',a.get('rollpid')); print('  ',' '.join('%s=%s'%(k,s.get(k.lower())) for k in K if s.get(k.lower()) is not None))
            if 'flight_model.cfg' in f and any(x in b.lower() for x in ('hjet','visionjet','tbm960','tbm 960')): m=lit(os.path.join(b,f['flight_model.cfg'])); print('   VOL',' '.join('%s=%s'%(k,m.get(k.lower())) for k in F if m.get(k.lower()) is not None))
