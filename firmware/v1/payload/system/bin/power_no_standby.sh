#!/system/bin/sh
# No-standby policy: keep box awake; red power key does real poweroff via patched PhoneWindowManager.
i=0
while [ $i -lt 10 ]; do
    settings put global stay_on_while_plugged_in 7
    settings put system screen_off_timeout 2147483647
    settings put secure sleep_timeout 2147483647
    settings put secure screensaver_enabled 0
    settings put secure screensaver_activate_on_sleep 0
    settings put secure screensaver_activate_on_dock 0
    if [ "$(settings get global stay_on_while_plugged_in)" = "7" ]; then
        exit 0
    fi
    i=$((i + 1))
    sleep 2
done
exit 0
