#!/system/bin/sh
# Power LED control for this box (GPIOAO_11 via sys_led):
# Verified on clean power-on state: brightness=255 drives GPIOAO_11 low -> GREEN LED ON (working).
# brightness=0 drives GPIOAO_11 high -> RED LED ON; real poweroff cuts power and LED turns off.
# Keep trigger=none and brightness=255 while Android is running.
i=0
while [ $i -lt 40 ]; do
    if [ -e /sys/class/leds/sys_led/brightness ]; then
        echo none > /sys/class/leds/sys_led/trigger 2>/dev/null
        echo 255 > /sys/class/leds/sys_led/brightness
        if [ "$(cat /sys/class/leds/sys_led/brightness)" = "255" ]; then
            exit 0
        fi
    fi
    i=$((i + 1))
    sleep 2
done
exit 0
