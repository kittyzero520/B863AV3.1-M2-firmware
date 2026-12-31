#!/system/bin/sh
# Early post-fs-data bootstrap: runs before zygote/system_server and before Aerial first draw.
# Disable SetupWizard as soon as PackageManager accepts commands, so Aerial never lists its "stock home" house tile.

n=0
while [ "$n" -lt 180 ]; do
    n=$((n + 1))
    if service check package 2>/dev/null | grep -q "found"; then
        pm disable-user --user 0 org.lineageos.setupwizard 2>/dev/null
        if pm list packages -d 2>/dev/null | grep -q "package:org.lineageos.setupwizard"; then
            break
        fi
    fi
    sleep 1
done

n=0
while [ "$n" -lt 90 ]; do
    n=$((n + 1))
    settings put global low_power_standby_enabled 0 2>/dev/null
    if [ "$(settings get global low_power_standby_enabled 2>/dev/null)" = "0" ]; then
        break
    fi
    sleep 1
done

pm disable-user --user 0 org.lineageos.setupwizard 2>/dev/null
settings put global low_power_standby_enabled 0 2>/dev/null
exit 0
