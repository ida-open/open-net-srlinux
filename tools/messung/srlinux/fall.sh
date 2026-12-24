#!/bin/bash
# Führt einen Messfall in der Messumgebung aus. Aufruf: fall.sh <version> <skript> [argumente]
# GRENZE beendet den Lauf im Container; ein von außen abgebrochenes make ließe ihn weiterlaufen.
VER=$1
FALL=$2
shift 2
N=messung-srl-${VER//./-}
case $FALL in
  netconf-leserecht) exec timeout "${GRENZE:-1500}" bash netconf-leserecht.sh "$VER" ;;
  # Diese Skripte nehmen ihre Argumente selbst.
  s3|s4|s4b|s5|s12|s678) exec timeout "${GRENZE:-1500}" python "$FALL.py" "$N" "$VER" "$@" ;;
  # Alle anderen laden s678 als Bibliothek; x wählt dort keinen Schritt.
  *) exec timeout "${GRENZE:-1500}" python "$FALL.py" "$N" "$VER" x "$@" ;;
esac
