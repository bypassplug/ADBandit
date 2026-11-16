#!/bin/bash

echo "[+] Updating ADBandit..."

# Root folder
cd "$(dirname "$0")" || exit 1

# Grab the latest version from GitHub
git pull https://github.com/bypassplug/ADBandit.git

# Reinstall dependencies
pip install -r requirements.txt

echo "[+] Update complete."