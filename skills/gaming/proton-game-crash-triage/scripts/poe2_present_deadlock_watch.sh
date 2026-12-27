#!/bin/bash
# Watch PoE2's Client.txt for the "Deadlock ... Present" freeze, which never
# recovers and leaves the game grabbing X input (screen looks dead, hard
# power-off needed). After 20s with no new log output, kill the game so the
# desktop comes back.
LOG="${POE2_LOG:-/media/attila/SP PHD U3/SteamLibrary/steamapps/common/Path of Exile 2/logs/Client.txt}"
OUT="${POE2_WATCH_LOG:-/home/attila/poe2_freeze_watch.log}"

tail -F -n0 "$LOG" 2>/dev/null | while IFS= read -r line; do
  case "$line" in
    *"Deadlock detected"*"Present"*)
      size1=$(stat -c %s "$LOG" 2>/dev/null)
      sleep 20
      size2=$(stat -c %s "$LOG" 2>/dev/null)
      if [ "$size1" = "$size2" ] && ! tail -5 "$LOG" | grep -q "Recovered from deadlock"; then
        echo "$(date '+%F %T') Present deadlock, no recovery in 20s: killing game" >> "$OUT"
        pkill -9 -f "PathOfExileSteam[.]exe"
      else
        echo "$(date '+%F %T') Present deadlock, but log advanced/recovered: not killing" >> "$OUT"
      fi
      ;;
  esac
done
