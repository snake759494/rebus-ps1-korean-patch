#!/bin/sh
cd "$(dirname "$0")/.."
timeout 10 python tools/emu.py '{"cmd":"quit"}' >/dev/null 2>&1; sleep 2
(GAME="$PWD/${1:-Rebus (Korean).cue}" PORT=46610 nohup python tools/host.py > work/host.log 2>&1 &)
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do sleep 2; grep -q listening work/host.log && break; done; tail -1 work/host.log
