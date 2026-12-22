#!/bin/sh
cd "$(dirname "$0")"
python3 -m pip install --quiet --upgrade edge-tts
python3 make_voiceovers.py "$@"
