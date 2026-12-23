#!/bin/bash
# Films a whole level for a tutor: for each theme, voice and montage (theme.py prep) and the lip sync asked from fal (fal_sync.py);
# then, theme by theme, the lip sync fetched, the mouth at rest put back and the clips cut (theme.py finish). The themes are at fal
# together, so a level takes about an hour. A theme already sent or already lip-synced is not done twice: run it again after a stop.
# Run from the root of the repository, then check the level with tools/video/check.py before it goes online.
# Usage: tools/video/level.sh PAIR LEVEL TUTOR WORKROOT        e.g. tools/video/level.sh fr-en B1 youssef /tmp/work
set -u; PAIR=$1; L=$2; TUTOR=$3; ROOT=$4
COUNT=$(python3 -c "import json;print(len(json.load(open('course/$PAIR/$L.json'))['themes']))")
for n in $(seq 1 $COUNT); do W=$ROOT/${L}_$n; [ -f $W/job.json ] && continue
  mkdir -p $W && cp tools/video/gestures/${TUTOR}_shut.npy $W/shut.npy          # the same closed mouth in every theme
  [ -f $W/all.mp4 ] || python3 tools/video/theme.py prep $PAIR $L $n $TUTOR $W 2>&1 | tail -1 | sed "s/^/$L-$n prep: /"
  python3 tools/video/fal_sync.py $W submit 2>&1 | tail -1 | sed "s/^/$L-$n submit: /"
done
for n in $(seq 1 $COUNT); do W=$ROOT/${L}_$n
  [ -f $W/synced.mp4 ] || python3 tools/video/fal_sync.py $W wait 2>&1 | tail -1 | sed "s/^/$L-$n fal: /"
  [ -f $W/synced.mp4 ] || { echo "$L-$n NO LIP SYNC, theme skipped"; continue; }       # without it theme.py finish would call fal itself, with no files
  python3 tools/video/theme.py finish $PAIR $L $n $TUTOR $W x x 2>&1 | tail -1 | sed "s/^/$L-$n /"
done
echo "LEVEL $L DONE"
