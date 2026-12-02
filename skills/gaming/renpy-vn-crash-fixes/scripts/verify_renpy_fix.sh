#!/usr/bin/env bash
# Post-launch verification for a Ren'Py/DDLC install.
#   verify_renpy_fix.sh <game_dir> [pgrep_pattern]
# game_dir: the dir holding traceback.txt / log.txt / the launcher.
# pattern : optional pgrep -f pattern (default: the game dir's leaf name).
# Set SHOT=/path.png to also grab a window screenshot for a vision check.
# Exit 0 only if the process is alive, no traceback, zero font errors, window up.
set -uo pipefail

game=${1:?usage: verify_renpy_fix.sh <game_dir> [pgrep_pattern]}
pat=${2:-$(basename "$game")}
export DISPLAY=${DISPLAY:-:0}
fail=0

if pgrep -f "$pat" >/dev/null; then
    echo "process      : alive"
else
    echo "process      : DEAD"; fail=1
fi

if [ -e "$game/traceback.txt" ]; then
    echo "traceback    : PRESENT -> $(grep -m1 'Exception:' "$game/traceback.txt" || echo unreadable)"
    fail=1
else
    echo "traceback    : none"
fi

n=$(grep -c "Could not find font" "$game/log.txt" 2>/dev/null || true)
n=${n:-0}
echo "font errors  : $n"
[ "$n" -eq 0 ] || fail=1

w=$(xdotool search --onlyvisible --name "$pat" 2>/dev/null | head -1 || true)
if [ -n "${w:-}" ]; then
    echo "window       : $w ($(xdotool getwindowname "$w" 2>/dev/null))"
    eval "$(xdotool getwindowgeometry --shell "$w")"
    echo "geometry     : ${WIDTH}x${HEIGHT}+${X}+${Y}"
    if [ -n "${SHOT:-}" ]; then
        ffmpeg -y -loglevel error -f x11grab -video_size "${WIDTH}x${HEIGHT}" \
            -i ":0.0+${X},${Y}" -frames:v 1 "$SHOT" && echo "screenshot   : $SHOT"
    fi
else
    echo "window       : none"; fail=1
fi

exit $fail
