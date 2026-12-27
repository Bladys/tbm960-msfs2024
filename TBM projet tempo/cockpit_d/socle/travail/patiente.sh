#!/bin/bash
# patiente.sh <fichier> <motif> : au plus 112 s, puis l'heure et la fin du fichier
for i in $(seq 1 14); do grep -q "$2" "$1" 2>/dev/null && break; sleep 8; done; date +%H:%M; tail -n "${3:-5}" "$1" | cut -c1-300
