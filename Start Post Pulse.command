#!/bin/bash
# Double-click to start Post Pulse with the link reader.
cd "$(dirname "$0")"
if command -v python3 >/dev/null 2>&1; then
  python3 postpulse_helper.py
else
  echo "Python 3 is needed for the link reader. Install it from https://www.python.org/downloads/"
  echo "You can still open PostPulse.html directly and paste post text."
  read -n 1 -s -r -p "Press any key to close."
fi
