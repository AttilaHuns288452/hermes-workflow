#!/bin/bash
# Acer Nitro 4-zone keyboard backlight control (acer-wmi-linuwu driver).
# Usage:
#   nitro-kb 4287f5              all zones one colour
#   nitro-kb 4287f5 60           ... at 60% brightness
#   nitro-kb ff0000,00ff00,0000ff,ff00ff   per zone (left to right)
#   nitro-kb mode 1 5 100 1      breathing, speed 5, 100%, right to left
#   nitro-kb off
set -euo pipefail
KB=/sys/devices/platform/acer-wmi/four_zoned_kb

die() { echo "nitro-kb: $*" >&2; exit 1; }
[ -d "$KB" ] || die "four_zoned_kb not present. Driver not loaded? sudo modprobe acer_wmi"

case "${1:-}" in
  off)  echo 000000,000000,000000,000000,0 | sudo tee "$KB/per_zone_mode" ;;
  mode) # colour stays as-is, only the effect changes
        shift; [ $# -eq 4 ] || die "mode needs: <0-7> <1-9> <0-100> <1|2>"
        echo "$1,$2,$3,$4,255,255,255" | sudo tee "$KB/four_zone_mode" ;;
  "")   cat "$KB/per_zone_mode" "$KB/four_zone_mode" 2>/dev/null || true ;;
  *)    arg="$1"; bri="${2:-100}"
        if [[ "$arg" == *,* ]]; then
          [ "$(echo "$arg" | tr ',' '\n' | wc -l)" -eq 4 ] || die "need exactly 4 zones"
          echo "$arg,$bri" | sudo tee "$KB/per_zone_mode"
        else
          echo "$arg,$arg,$arg,$arg,$bri" | sudo tee "$KB/per_zone_mode"
        fi ;;
esac
# read back what the firmware took; a successful echo is not success
echo "--- now: per_zone=$(cat "$KB/per_zone_mode" 2>/dev/null || echo n/a)"
