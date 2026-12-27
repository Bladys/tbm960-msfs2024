. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"
D="$SP/avion/corr/train"; DW="$W/avion/corr/train"
vue() { bash "$SP/nez3/b.sh" 200 --python "$W/avion/src/rendre_avion.py" -- "$DW/projet_vue" "$DW/img" - 1400 34 "$@" 2>&1 | grep -i "error\|erreur\|ecrit\|image\|TEMPS\|PLEINE" | tail -1 | cut -c1-160; date +%T; }
vue centre=6.2,-26.5,-85.5 dir=.15,-1,-.1 large=9 ratio=.72 soleil=-.6,-.6,.4 sol=0 etat=TRAIN:0,AMORTISSEUR:0 nom=d24_charniere_ar
vue centre=0,-27,-89 dir=-.35,-.85,-.45 large=20 ratio=.72 soleil=-.3,-.8,.2 sol=0 etat=TRAIN:0,AMORTISSEUR:0 nom=d03_fente
vue centre=0,-27,-84 dir=.5,-.8,-.4 large=28 ratio=.75 soleil=.5,-.7,-.4 sol=0 etat=TRAIN:100,AMORTISSEUR:0 nom=d23_bords
vue centre=0,-35.5,-49.6 dir=-.6,-.1,-.8 large=12 ratio=1 soleil=-.6,.4,-.6 sol=0 etat=TRAIN:100,AMORTISSEUR:0 nom=d26_chrome
vue centre=0,-47.6,-46.3 dir=.25,.12,1 large=16 ratio=1 soleil=.4,.5,.8 sol=1 etat=TRAIN:100,AMORTISSEUR:68 nom=d32_pneu_face
vue centre=0,-51,-46.3 dir=1,.06,.25 large=17 ratio=.6 soleil=.7,.4,.5 sol=1 etat=TRAIN:100,AMORTISSEUR:68 nom=d08_contact
vue centre=0,-30,-62 dir=.8,-.28,.52 large=62 ratio=.72 soleil=.7,-.1,.5 sol=0 etat=TRAIN:100,AMORTISSEUR:0 nom=c1_100
vue centre=0,-25,-48 dir=.35,-.9,.45 large=18 ratio=.72 soleil=-.4,-.6,.5 sol=0 etat=TRAIN:0,AMORTISSEUR:0 nom=d02_bord_avant
vue centre=6.4,-28.5,-66 dir=-1,-.12,.12 large=46 ratio=.45 soleil=-.6,.3,.5 sol=0 etat=TRAIN:100,AMORTISSEUR:0 nom=d36_dedans_g
vue centre=1.82,-27.9,-46.96 dir=.05,.03,1 large=9 ratio=1 soleil=.35,.35,.9 sol=0 etat=TRAIN:100,AMORTISSEUR:68 nom=d13_phare
