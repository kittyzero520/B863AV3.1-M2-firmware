#!/system/bin/sh
PUBKEY="QAAAAL/SRWPBYhFRc9Shk2QF3XfNsTE2VQvfEyfjl5WFLE28ALhR/sYgdEkoAWgoAF/S2gLW8yzEzD/tuU2HApCa4tJnlHvF2sNO6Tm0nFLhl4aCsJFR+zXUjnyjvr2lHKJY9ek23E9GKk4ysLZdEEfIVCO+PDaqhY5t2mMhLP0e379nAVi0/3qKYbwQBzUzPFhzCbsULp1HLQXngqOZtRt0XMiAPVHm096YvTltLfR1bkqLqw53BVo4yw5kydBwS2lE9YgI5SJqAZB6GQaJlW4MOKKkH7R7zoACjPM/ULZPD3vae63K5mN+gde7mXoSc6Ix5ThAwjpSva2nTqHAZY3AC5uQe2q/NCG4TYuQE/ePtbNOgyLCLooKe7QfdXtUDrlj3me/UeI6woccDQ0XcPhR3lyuR78EJCrMRDxMRx33vv0bYBRCsHHgTGOs+fSYX3GQQsP5Js+fadgOukyVU6OBq+X79OCtjw+eVyAoH8V1Y4SCWbIrjtR1rbGOT4y4MWQOEZ+OtdpLABpkwJjzSVSUNeTEmFDVYucnz9ByDE4CsaXjhYcxY1f5qzT17k3Y7PyNNjoAjYj9XFAGhNXkVmGVqsoME2G8r/j/iIFmpnK7IPsNufCYOIgg4aeKK/Hoi3h4HF0OK5CLTAAErgNuz8ywCIhJtPBHgb+vWuvWqC1R5Ojz9cAniwEAAQA= kittyzero@kittyzerodeMacBook-Pro.local"
WCFG=/data/misc/apexdata/com.android.wifi/WifiConfigStore.xml

fix_adb_keys() {
    mkdir -p /data/misc/adb 2>/dev/null
    chown system:shell /data/misc/adb 2>/dev/null
    chmod 2750 /data/misc/adb 2>/dev/null
    chcon u:object_r:adb_keys_file:s0 /data/misc/adb 2>/dev/null
    touch /data/misc/adb/adb_keys 2>/dev/null
    if ! grep -qF "$PUBKEY" /data/misc/adb/adb_keys 2>/dev/null; then
        echo "$PUBKEY" >> /data/misc/adb/adb_keys
    fi
    chown system:shell /data/misc/adb/adb_keys 2>/dev/null
    chmod 0640 /data/misc/adb/adb_keys 2>/dev/null
    chcon u:object_r:adb_keys_file:s0 /data/misc/adb/adb_keys 2>/dev/null
}

fix_wifi_mac() {
    settings put global wifi_connected_mac_randomization_enabled 0 2>/dev/null
    settings put global wifi_non_persistent_mac_randomization_force_enabled 0 2>/dev/null
    [ -f "$WCFG" ] || return 0
    grep -q '<int name="MacRandomizationSetting" value="[^0]"' "$WCFG" 2>/dev/null || return 0
    TMP_WMAC=/data/local/tmp/.b863_wmac_list
    rm -f "$TMP_WMAC" 2>/dev/null
    awk '
        function dec(s) { gsub(/&quot;/, "\"", s); gsub(/&amp;/, "\\&", s); gsub(/&lt;/, "<", s); gsub(/&gt;/, ">", s); return s }
        /<WifiConfiguration>/ { inb=1; ssid=""; psk=""; macv=0 }
        inb && /<string name="SSID">/ { s=$0; sub(/.*<string name="SSID">/,"",s); sub(/<\/string>.*/,"",s); ssid=dec(s); gsub(/^"|"$/,"",ssid) }
        inb && /<string name="PreSharedKey">/ { s=$0; sub(/.*<string name="PreSharedKey">/,"",s); sub(/<\/string>.*/,"",s); psk=dec(s); gsub(/^"|"$/,"",psk) }
        inb && /<int name="MacRandomizationSetting"/ { s=$0; sub(/.*value="/,"",s); sub(/".*/,"",s); macv=s+0 }
        /<\/WifiConfiguration>/ {
            if (inb && macv != 0 && ssid != "") {
                printf "%s\t%s\n", ssid, psk
            }
            inb=0
        }
    ' "$WCFG" 2>/dev/null > "$TMP_WMAC"
    converted=0
    while IFS="$(printf '\t')" read -r ssid psk; do
        [ -n "$ssid" ] || continue
        if [ -n "$psk" ]; then
            cmd wifi add-network "$ssid" wpa2 "$psk" -r none 2>/dev/null
        else
            cmd wifi add-network "$ssid" open -r none 2>/dev/null
        fi
        converted=1
    done < "$TMP_WMAC"
    rm -f "$TMP_WMAC" 2>/dev/null
    if [ "$converted" = "1" ] && iw dev wlan0 link 2>/dev/null | grep -q "Connected to"; then
        svc wifi disable 2>/dev/null
        sleep 3
        svc wifi enable 2>/dev/null
    fi
}

fix_eth_mac() {
    if [ -e /sys/class/net/eth0/address ]; then
        if [ "$(cat /sys/class/net/eth0/address 2>/dev/null)" != "02:00:00:10:22:01" ]; then
            ip link set dev eth0 down 2>/dev/null
            ip link set dev eth0 address 02:00:00:10:22:01 2>/dev/null
            ip link set dev eth0 up 2>/dev/null
        fi
    fi
}

fix_adb_keys
fix_wifi_mac
fix_eth_mac
setprop persist.sys.locale zh-Hans-CN 2>/dev/null
setprop persist.sys.language zh 2>/dev/null
setprop persist.sys.country CN 2>/dev/null
settings put global low_power_standby_enabled 0 2>/dev/null
settings put global device_provisioned 1 2>/dev/null
settings put global device_name B863AV3.1-M2 2>/dev/null
settings put global bluetooth_name B863AV3.1-M2 2>/dev/null
settings put secure bluetooth_name B863AV3.1-M2 2>/dev/null
setprop bluetooth.device.default_name B863AV3.1-M2 2>/dev/null
setprop persist.bluetooth.name B863AV3.1-M2 2>/dev/null
settings put secure user_setup_complete 1 2>/dev/null
settings put secure tv_user_setup_complete 1 2>/dev/null
pm disable org.lineageos.remotebuttons/.PairingPromptReceiver 2>/dev/null
pm uninstall --user 0 org.lineageos.updater 2>/dev/null
pm disable-user org.lineageos.updater 2>/dev/null
pm disable-user --user 0 org.lineageos.updater.auto_generated_rro_product__ 2>/dev/null
pm disable-user --user 0 org.lineageos.tv.launcher 2>/dev/null
pm disable-user --user 0 org.lineageos.setupwizard 2>/dev/null
pm disable-user --user 0 com.android.tv.feedbackconsent 2>/dev/null
pm disable-user --user 0 com.android.adservices.api 2>/dev/null
pm disable-user --user 0 com.android.ondevicepersonalization.services 2>/dev/null
pm disable-user --user 0 com.android.federatedcompute.services 2>/dev/null
settings put secure enabled_notification_listeners "" 2>/dev/null

i=0
restarted=0
while true; do
    i=$((i + 1))
    fix_adb_keys
    settings put global wifi_connected_mac_randomization_enabled 0 2>/dev/null
    fix_eth_mac
    fix_wifi_mac
    if [ "$i" -le 6 ]; then settings put global low_power_standby_enabled 0 2>/dev/null; fi
    echo none > /sys/class/leds/white:status/trigger 2>/dev/null
    echo none > /sys/class/leds/led_blue/trigger 2>/dev/null
    echo 255 > /sys/class/leds/white:status/brightness 2>/dev/null
    echo 0 > /sys/class/leds/led_blue/brightness 2>/dev/null

    settings put global adb_enabled 1 2>/dev/null
    if [ "$(getprop service.adb.tcp.port)" != "5555" ]; then
        setprop service.adb.tcp.port 5555 2>/dev/null
    fi
    setprop service.adb.root 1 2>/dev/null
    if [ "$restarted" = "0" ]; then
        APID=$(pidof adbd)
        if [ -n "$APID" ]; then
            U=$(awk '/^Uid:/{print $2}' /proc/$APID/status 2>/dev/null)
            if [ "$U" != "0" ]; then
                restarted=1
                setprop ctl.restart adbd 2>/dev/null
            else
                restarted=2
            fi
        fi
    fi

    settings put global wifi_sleep_policy 2 2>/dev/null
    /system/bin/iw dev wlan0 set power_save off 2>/dev/null

    cmd package set-home-activity app.orchard.tv/.MainActivity 2>/dev/null

    if [ "$i" -le 12 ]; then sleep 10; else sleep 60; fi
done
