# niveaux_puissance.sh <nom> : freins serres, manette a 40, 70 puis 100 %, 9 s chacune ; enregistre le son du jeu dans la vue du moment et donne le niveau a chaque palier
cd "/h/TBM 980/TBM 960/TBM projet tempo/enregistreur"; N=$1; D=34; PID=$(tasklist //FI "IMAGENAME eq FlightSimulator2024.exe" //FO CSV //NH | head -1 | cut -d'"' -f4)
L="GENERAL ENG THROTTLE LEVER POSITION:1;percent"
(timeout $((D + 12)) ./Ecoute.exe $PID ../sons/ecoute/$N.wav $D > /dev/null 2>&1) &
./Suivi.exe niveaux_$N.csv $D "ENG TORQUE:1;foot pounds" "PROP RPM:1;rpm" "TURB ENG N1:1;percent" "CAMERA STATE;Enum" "GROUND VELOCITY;knots" "BRAKE PARKING POSITION;Bool" a:1 "V:$L=40" a:11 "V:$L=70" a:21 "V:$L=100" a:31 "V:$L=0" 2>&1 | tail -1 | tr -d '\r' | cut -c1-120; wait
nice -n 10 ../venv/Scripts/python.exe -X utf8 - $N <<'PY'
import csv, sys, wave, numpy as np
from scipy.signal import butter, sosfilt
n = sys.argv[1]; w = wave.open("../sons/ecoute/%s.wav" % n); c, l, fe = w.getnchannels(), w.getsampwidth(), w.getframerate(); b = w.readframes(w.getnframes())
x = (np.frombuffer(b, np.int16) / 32768 if l == 2 else np.frombuffer(b, np.float32).astype(float)).reshape(-1, c)
R = list(csv.DictReader(open("niveaux_%s.csv" % n, encoding="utf-8"), delimiter=";")); k = lambda d: next(q for q in R[0] if q.startswith(d)); g = lambda d: np.array([float(r[k(d)]) for r in R]); T = g("t")
grave, aigu = butter(4, 400, "low", fs=fe, output="sos"), butter(4, 1500, "high", fs=fe, output="sos"); d = lambda y: 10 * np.log10(np.mean(y ** 2) + 1e-12)
print(n, "vue %d, vitesse max %.1f kt" % (g("CAMERA STATE")[-1], g("GROUND VELOCITY").max()))
for a in (7, 17, 27):
    m = (T > a) & (T < a + 3); y = x[int(a * fe):int((a + 3) * fe), :2]
    print("  couple %5.1f %% ; helice %4.0f ; Ng %.1f ; niveau G %.1f D %.1f dB ; graves %.1f ; aigus %.1f" % (g("ENG TORQUE")[m].mean() / 24.42, g("PROP RPM")[m].mean(), g("TURB ENG N1")[m].mean(), d(y[:, 0]), d(y[:, -1]), d(sosfilt(grave, y.mean(1))), d(sosfilt(aigu, y.mean(1)))))
PY
