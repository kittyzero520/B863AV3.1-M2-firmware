#!/usr/bin/env python3
"""
Repack S905L3A_安卓14_ATV_Mod_线刷包.img from the unmodified base image
(S905L3A_安卓14_ATV_Mod_Aerial桌面_ADB_线刷包.img) on macOS (no root mount needed).

Pipeline (mirrors the verified release build):
  1. ampack unpack base .img -> pack_input
  2. In-place ext4 overwrite of /system/framework/services.jar data blocks
     (preserves inode / mode / uid / gid / security.selinux xattr)
  3. debugfs remove stale oat/arm/services.{odex,vdex,art} and add payload scripts/rc
  4. e2fsck -fy then -fn clean; verify modes/uid/gid/SELinux label and dumped content
  5. ampack pack --out-ver v2 --out-align 4 + ampack verify + unpack compare
  6. Assert base .img SHA-256 unchanged

Usage:
  python3 build_flash.py [base_img] [out_img]
Env overrides:
  DEBUGFS, E2FSCK, AMPACK
"""
import os
import sys
import re
import struct
import hashlib
import subprocess
import shutil
import math
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
PAYLOAD = os.path.join(HERE, 'payload', 'system')

BASE_IMG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    REPO, 'S905L3A_安卓14_ATV_Mod_Aerial桌面_ADB_线刷包.img')
OUT_IMG = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
    os.path.dirname(os.path.abspath(BASE_IMG)), 'S905L3A_安卓14_ATV_Mod_线刷包.rebuilt.img')

DBG = os.environ.get('DEBUGFS', '/opt/homebrew/opt/e2fsprogs/sbin/debugfs')
E2FSCK = os.environ.get('E2FSCK', '/opt/homebrew/opt/e2fsprogs/sbin/e2fsck')
AMPACK = os.environ.get('AMPACK', '/tmp/ampack/target/release/ampack')

BASE_IMG_SHA = 'b3a127bce4883c1d7c38259f260d276a93a4bf2c6dae425521e6ce7ec5304965'
PATCHED_JAR = os.path.join(PAYLOAD, 'framework', 'services.jar')
EXPECTED_JAR_SHA = 'b93f01370868084c3d4de99c20ec3db5c8967c36d085a4a257da7a07ae165794'
ORIG_JAR_SIZE = 20975879
SELINUX_LABEL = b'u:object_r:system_file:s0\x00'


def run(cmd, check=True):
    print('+', ' '.join(str(c) for c in cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.stdout:
        print(r.stdout[-4000:], flush=True)
    if r.stderr:
        print(r.stderr[-2000:], file=sys.stderr, flush=True)
    if check and r.returncode != 0:
        raise RuntimeError(f'command failed rc={r.returncode}: {cmd}')
    return r


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while True:
            b = f.read(1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


assert os.path.exists(BASE_IMG), f'base image missing: {BASE_IMG}'
assert sha256_file(BASE_IMG) == BASE_IMG_SHA, 'base image sha256 mismatch (unexpected base version)'
assert hashlib.sha256(open(PATCHED_JAR, 'rb').read()).hexdigest() == EXPECTED_JAR_SHA

work_root = tempfile.mkdtemp(prefix='b863_flash_')
WORK_IN = os.path.join(work_root, 'pack_input')
STAGE = os.path.join(work_root, 'stage')
os.makedirs(STAGE)
run([AMPACK, 'unpack', BASE_IMG, WORK_IN])

sys_part = os.path.join(WORK_IN, 'system.PARTITION')
st = run([DBG, '-R', 'stat /system/framework/services.jar', sys_part]).stdout
m = re.search(r'Inode:\s+(\d+)', st)
assert m, f'cannot parse inode from debugfs stat: {st}'
ino_num = int(m.group(1))
assert f'Size: {ORIG_JAR_SIZE}' in st, 'unexpected services.jar size in system.PARTITION'

jar_bytes = open(PATCHED_JAR, 'rb').read()
assert len(jar_bytes) == ORIG_JAR_SIZE

# 1. overwrite services.jar blocks in place via ext4 extent tree
with open(sys_part, 'r+b') as f:
    f.seek(1024)
    sb = f.read(1024)
    bs = 1024 << struct.unpack_from('<I', sb, 0x18)[0]
    ipg = struct.unpack_from('<I', sb, 0x28)[0]
    ino_size = struct.unpack_from('<H', sb, 0x58)[0]
    feat_incompat = struct.unpack_from('<I', sb, 0x60)[0]
    desc_size = struct.unpack_from('<H', sb, 0xFE)[0] if (feat_incompat & 0x80) else 32
    if desc_size < 64:
        desc_size = 32

    g = (ino_num - 1) // ipg
    idx = (ino_num - 1) % ipg
    gd_off = bs + g * desc_size
    f.seek(gd_off)
    gd = f.read(desc_size)
    tbl_lo = struct.unpack_from('<I', gd, 8)[0]
    tbl_hi = struct.unpack_from('<I', gd, 40)[0] if desc_size >= 64 else 0
    tbl = tbl_lo | (tbl_hi << 32)
    ino_disk_off = tbl * bs + idx * ino_size
    f.seek(ino_disk_off)
    ino_bytes = bytearray(f.read(ino_size))

    mode = struct.unpack_from('<H', ino_bytes, 0)[0]
    uid = struct.unpack_from('<H', ino_bytes, 2)[0]
    assert mode == 0o100644 and uid == 0, f'inode {ino_num} mode/uid mismatch {oct(mode)} {uid}'
    assert struct.unpack_from('<I', ino_bytes, 4)[0] == ORIG_JAR_SIZE

    block_map = {}

    def walk_extent_node(node_bytes):
        magic, entries, max_e, depth = struct.unpack_from('<HHHH', node_bytes, 0)
        assert magic == 0xf30a, hex(magic)
        if depth == 0:
            for i in range(entries):
                off = 12 + i * 12
                ee_block, ee_len, ee_start_hi, ee_start_lo = struct.unpack_from('<IHHI', node_bytes, off)
                l = ee_len if ee_len <= 32768 else (ee_len & 0x7fff)
                phys = (ee_start_hi << 32) | ee_start_lo
                for j in range(l):
                    block_map[ee_block + j] = phys + j
        else:
            for i in range(entries):
                off = 12 + i * 12
                _, ei_leaf_lo, ei_leaf_hi = struct.unpack_from('<IIH', node_bytes, off)
                leaf = (ei_leaf_hi << 32) | ei_leaf_lo
                f.seek(leaf * bs)
                walk_extent_node(f.read(bs))

    walk_extent_node(bytes(ino_bytes[40:100]))
    nblocks = math.ceil(ORIG_JAR_SIZE / bs)
    assert all(i in block_map for i in range(nblocks)), 'missing extent blocks'
    phys_list = [block_map[i] for i in range(nblocks)]

    for lb in range(nblocks):
        chunk = jar_bytes[lb * bs:(lb + 1) * bs]
        f.seek(phys_list[lb] * bs)
        f.write(chunk)
    f.flush()
    os.fsync(f.fileno())

    got = bytearray()
    for lb in range(nblocks):
        f.seek(phys_list[lb] * bs)
        got.extend(f.read(bs))
    assert hashlib.sha256(bytes(got[:ORIG_JAR_SIZE])).hexdigest() == EXPECTED_JAR_SHA
print('In-place ext4 overwrite verified OK (inode', ino_num, ')', flush=True)

# 2. debugfs remove stale oat and add scripts
label_path = os.path.join(STAGE, 'selinux_label.bin')
open(label_path, 'wb').write(SELINUX_LABEL)

files_to_add = [
    ('bin/power_no_standby.sh', '/system/bin/power_no_standby.sh', '0100755'),
    ('etc/init/zz_power_no_standby.rc', '/system/etc/init/zz_power_no_standby.rc', '0100644'),
    ('bin/power_led.sh', '/system/bin/power_led.sh', '0100755'),
    ('etc/init/zz_power_led.rc', '/system/etc/init/zz_power_led.rc', '0100644'),
]
cmds = [
    'rm /system/framework/oat/arm/services.odex',
    'rm /system/framework/oat/arm/services.vdex',
    'rm /system/framework/oat/arm/services.art',
]
for rel, dst, mode_s in files_to_add:
    src_p = os.path.join(PAYLOAD, rel)
    cmds += [
        f'write {src_p} {dst}',
        f'sif {dst} mode {mode_s}',
        f'sif {dst} uid 0',
        f'sif {dst} gid 0',
        f'ea_set -f {label_path} {dst} security.selinux',
    ]
cmds.append('quit')
cmdfile = os.path.join(STAGE, 'debugfs_cmds.txt')
open(cmdfile, 'w').write('\n'.join(cmds) + '\n')
run([DBG, '-w', '-f', cmdfile, sys_part])

# 3. e2fsck clean
r = run([E2FSCK, '-fy', sys_part], check=False)
assert r.returncode in (0, 1), f'e2fsck -fy failed rc={r.returncode}'
run([E2FSCK, '-fn', sys_part])

for rel, dst, mode_s in files_to_add:
    out = run([DBG, '-R', f'stat {dst}', sys_part]).stdout
    assert f'Mode:  {mode_s[-4:]}' in out and 'User:     0' in out and 'Group:     0' in out, out
    ea = run([DBG, '-R', f'ea_list {dst}', sys_part]).stdout
    assert 'security.selinux' in ea and 'system_file' in ea, ea
out = run([DBG, '-R', 'stat /system/framework/services.jar', sys_part]).stdout
assert 'Mode:  0644' in out and 'User:     0' in out

for rel, dst, _ in files_to_add + [('framework/services.jar', '/system/framework/services.jar', '')]:
    tmp_out = os.path.join(STAGE, 'check_' + os.path.basename(dst))
    run([DBG, '-R', f'dump {dst} {tmp_out}', sys_part])
    assert sha256_file(tmp_out) == sha256_file(os.path.join(PAYLOAD, rel)), f'dump mismatch {dst}'
    os.remove(tmp_out)
print('All dumped payload files match byte-for-byte', flush=True)

# 4. pack with ampack and verify
run([AMPACK, 'pack', '--out-ver', 'v2', '--out-align', '4', WORK_IN, OUT_IMG])
run([AMPACK, 'verify', OUT_IMG])

unp = os.path.join(work_root, 'unpack_verify')
os.makedirs(unp)
run([AMPACK, 'unpack', OUT_IMG, unp])
for name in sorted(os.listdir(WORK_IN)):
    src_p = os.path.join(WORK_IN, name)
    cand = None
    for root, _, files in os.walk(unp):
        if name in files:
            cand = os.path.join(root, name)
            break
    assert cand is not None, f'{name} missing in unpacked output'
    same = (sha256_file(src_p) == sha256_file(cand))
    print(f'  {name}: match={same}', flush=True)
    if name != 'system.PARTITION':
        assert same, f'non-system item changed: {name}'

assert sha256_file(BASE_IMG) == BASE_IMG_SHA, 'base img changed!'
shutil.rmtree(work_root, ignore_errors=True)
print('Base flash img untouched (sha256 verified).', flush=True)
print('NEW_IMG=' + OUT_IMG, flush=True)
print('ALL_DONE_OK', flush=True)
