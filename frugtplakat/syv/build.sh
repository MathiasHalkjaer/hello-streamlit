#!/bin/sh
cd "$(dirname "$0")"; for f in ${@:-drejeskiven skiven2 taarnet reolen ordene fire stien}; do timeout 110 python3 syv.py $f 2>&1 | tail -5 & done; wait
