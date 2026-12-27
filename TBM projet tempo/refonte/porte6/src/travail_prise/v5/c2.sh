# controles du controleur independant refaits sur la version 4 : maillage, rep.pkl, facettes
. "/h/TBM 980/TBM 960/TBM projet tempo/refonte/env.sh"; cd "/h/TBM 980/TBM 960/TBM projet tempo"; V=refonte/porte6/src/travail_prise/v5; cp $V/ctl/gele_pieces6_porte.blend $V/c2/neuf.blend
LIMITE=1500 bl "H:/TBM 980/TBM 960/TBM projet tempo/$V/run.py" "H:/TBM 980/TBM 960/TBM projet tempo/$V/c2/dump.py" | cut -c1-100
for f in topo ids mes facettes fin; do echo "--- $f"; $PY $V/run.py $V/c2/$f.py; done
