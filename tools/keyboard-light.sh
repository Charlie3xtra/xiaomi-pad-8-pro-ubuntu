#!/bin/sh
# Xiaomi Pad 8 Pro Nanosic cover. No writes unless --restore is specified.
set -eu
led=/sys/class/leds/nanosic::kbd_backlight
case "${1:---check}" in
    --check) restore=0 ;;
    --restore) restore=1 ;;
    *) echo 'Usage: keyboard-light.sh [--check|--restore]' >&2; exit 2 ;;
esac
n=0
while [ "$restore" = 1 ] && [ ! -e "$led/brightness" ] && [ "$n" -lt 20 ]; do
    sleep 1
    n=$((n+1))
done
[ -e "$led/brightness" ] || { echo 'Cover LED absent'; exit 0; }
max=$(cat "$led/max_brightness")
current=$(cat "$led/brightness")
case "$max" in ''|*[!0-9]*) exit 1 ;; esac
case "$current" in ''|*[!0-9]*) exit 1 ;; esac
[ "$max" -ge 1 ] && [ "$max" -le 255 ] || exit 1
echo "Cover brightness $current/$max"
[ "$restore" = 1 ] && [ "$current" -eq 0 ] || exit 0
target=$(( (max * 60 + 99) / 100 ))
printf '%s\n' "$target" > "$led/brightness"
sleep 1
after=$(cat "$led/brightness")
echo "Readback $after/$max"
[ "$after" -eq "$target" ]
