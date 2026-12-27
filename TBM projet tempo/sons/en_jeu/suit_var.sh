#!/bin/bash
# note les variables du moteur toutes les 0,4 s environ. usage : suit_var.sh fichier duree_s
F="$1"; D=$2; T0=$(date +%s%N); : > "$F"
while :; do
  T=$(( ($(date +%s%N) - T0) / 1000000 )); [ $T -gt $((D * 1000)) ] && break
  V=$(./Var.exe lire "TURB ENG N1:1;percent" "PROP RPM:1;rpm" "GENERAL ENG COMBUSTION:1;bool" "GENERAL ENG STARTER ACTIVE:1;bool" "TURB ENG IS IGNITING:1;bool" "ENG TORQUE:1;foot pounds" 2>/dev/null | sed 's/.*= //' | tr '\n' ' ')
  echo "$T $V" >> "$F"
done
