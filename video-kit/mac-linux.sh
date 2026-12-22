#!/bin/sh
cd "$(dirname "$0")"
python3 -m pip install --quiet --upgrade edge-tts imageio-ffmpeg pillow
python3 make_videos.py "$@"
