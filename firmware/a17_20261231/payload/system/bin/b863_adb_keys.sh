#!/system/bin/sh
# ensure USB debugging enabled and ADB keys authorized at post-fs-data
PUBKEY="QAAAAL/SRWPBYhFRc9Shk2QF3XfNsTE2VQvfEyfjl5WFLE28ALhR/sYgdEkoAWgoAF/S2gLW8yzEzD/tuU2HApCa4tJnlHvF2sNO6Tm0nFLhl4aCsJFR+zXUjnyjvr2lHKJY9ek23E9GKk4ysLZdEEfIVCO+PDaqhY5t2mMhLP0e379nAVi0/3qKYbwQBzUzPFhzCbsULp1HLQXngqOZtRt0XMiAPVHm096YvTltLfR1bkqLqw53BVo4yw5kydBwS2lE9YgI5SJqAZB6GQaJlW4MOKKkH7R7zoACjPM/ULZPD3vae63K5mN+gde7mXoSc6Ix5ThAwjpSva2nTqHAZY3AC5uQe2q/NCG4TYuQE/ePtbNOgyLCLooKe7QfdXtUDrlj3me/UeI6woccDQ0XcPhR3lyuR78EJCrMRDxMRx33vv0bYBRCsHHgTGOs+fSYX3GQQsP5Js+fadgOukyVU6OBq+X79OCtjw+eVyAoH8V1Y4SCWbIrjtR1rbGOT4y4MWQOEZ+OtdpLABpkwJjzSVSUNeTEmFDVYucnz9ByDE4CsaXjhYcxY1f5qzT17k3Y7PyNNjoAjYj9XFAGhNXkVmGVqsoME2G8r/j/iIFmpnK7IPsNufCYOIgg4aeKK/Hoi3h4HF0OK5CLTAAErgNuz8ywCIhJtPBHgb+vWuvWqC1R5Ojz9cAniwEAAQA= kittyzero@kittyzerodeMacBook-Pro.local"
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
setprop service.adb.root 1 2>/dev/null
setprop service.adb.tcp.port 5555 2>/dev/null
setprop persist.sys.usb.config adb 2>/dev/null
