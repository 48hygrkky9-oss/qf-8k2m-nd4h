#!/bin/bash
set -e
cd /home/sprite/work/calendar
python3 build.py
git add -A
git commit -qm "Update calendar $(date -u +%FT%TZ)" || true
git push -q origin main
sleep 3
curl -s "https://purge.jsdelivr.net/gh/48hygrkky9-oss/qf-8k2m-nd4h@main/cal.ics" >/dev/null || true
echo done
