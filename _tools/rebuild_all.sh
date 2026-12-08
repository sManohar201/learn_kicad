#!/bin/sh
# Rebuild + verify every level (L0 is hand-placed and not regenerated).
cd "$(dirname "$0")"
P="/c/Program Files/KiCad/10.0/bin/python.exe"
for f in build_level_0[1-9].py build_level_1[0-5].py; do "$P" "$f" | tail -1; done
for d in ../level_0[1-9]_* ../level_1[0-5]_*; do "$P" verify.py "$d"; done
