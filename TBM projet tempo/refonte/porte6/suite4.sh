#!/bin/bash
# export refait (vitres de hublot rendues au fuselage) puis suite3
cd "/h/TBM 980/TBM 960/TBM projet tempo"
bash refonte/porte6/suite2b.sh || exit 1
grep -q "^ok     1.7" refonte/porte6/montage/journaux/etape_1.7.txt || exit 1
bash refonte/porte6/suite3.sh
