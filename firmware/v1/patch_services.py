#!/usr/bin/env python3
"""
B863AV3.1-M2 (G12A / Android 14 phh Treble GSI) services.jar bytecode patch.

Patch target:
  com.android.server.policy.PhoneWindowManager.sleepDefaultDisplayFromPowerButton(...)
  -> mWindowManagerFuncs.shutdown(false)  (short-press & fallback branches all funnel here)

Usage:
  python3 patch_services.py <orig_services.jar> <out_services.jar>

Safety:
  Only runs on the exact base services.jar (SHA-256 below) and verifies:
  - code_item header fields (registers=13, ins=4, outs=5, tries=0, insns_size=74)
  - expected original first 5 code units
  - file size unchanged (in-place zip entry overwrite, stored/no-compression, aligned)
  - only DEX sha1/adler32, method insn bytes and zip CRC32 fields differ
  - zip testzip() OK and every other entry byte-identical
"""
import sys
import zipfile
import struct
import hashlib
import zlib
import shutil

EXPECTED_ORIG_SHA256 = '9dc5bea726110f74295d0f76d6adbb6c58f08fa36441aed38bd264f2d9f613d5'
EXPECTED_OUT_SHA256 = 'b93f01370868084c3d4de99c20ec3db5c8967c36d085a4a257da7a07ae165794'

src = sys.argv[1] if len(sys.argv) > 1 else 'services.jar.orig'
dst = sys.argv[2] if len(sys.argv) > 2 else 'services.patched.jar'

raw_src = open(src, 'rb').read()
orig_sha = hashlib.sha256(raw_src).hexdigest()
if orig_sha != EXPECTED_ORIG_SHA256:
    raise SystemExit(f'Base services.jar sha256 mismatch: {orig_sha} != {EXPECTED_ORIG_SHA256}')

shutil.copyfile(src, dst)

zf = zipfile.ZipFile(src, 'r')
orig_dex = zf.read('classes2.dex')
dex = bytearray(orig_dex)
info = zf.getinfo('classes2.dex')
assert info.compress_type == zipfile.ZIP_STORED, 'classes2.dex must be stored uncompressed'

code_off = 3309096
regs, ins, outs, tries, dbg, isize = struct.unpack_from('<HHHHII', dex, code_off)
assert (regs, ins, outs, tries, isize) == (13, 4, 5, 0, 74), (regs, ins, outs, tries, isize)
expected_prefix = [0x9054, 0x280b, 0x106e, 0x160f, 0x0000]
orig_prefix = list(struct.unpack_from('<5H', dex, code_off + 16))
assert orig_prefix == expected_prefix, orig_prefix

field_idx = 10299   # PhoneWindowManager.mWindowManagerFuncs (0x283b)
method_idx = 33564  # WindowManagerFuncs.shutdown(Z)V (0x831c)
# iget-object v0, v9, field@10299 ; const/4 v1, 0 ; invoke-virtual {v0, v1}, method@33564 ; return-void
stub = [0x9054, field_idx, 0x0112, 0x2072, method_idx, 0x0010, 0x1012, 0x000f]
assert field_idx == 0x283b and method_idx == 0x831c
new_units = stub + [0x0000] * (isize - len(stub))
assert len(new_units) == isize
patch_bytes = struct.pack('<%dH' % isize, *new_units)
start = code_off + 16
end = start + len(patch_bytes)
dex[start:end] = patch_bytes

# Recompute DEX SHA-1 signature and Adler32 checksum
dex[12:32] = hashlib.sha1(dex[32:]).digest()
struct.pack_into('<I', dex, 8, zlib.adler32(dex[12:]) & 0xffffffff)
assert struct.unpack_from('<I', dex, 32)[0] == len(dex)

lh_off = info.header_offset
sig, ver, flags, comp, mtime, mdate, crc, csize, usize, fnlen, exlen = struct.unpack(
    '<IHHHHHIIIHH', open(dst, 'rb').read()[lh_off:lh_off + 30])
assert sig == 0x04034b50 and comp == 0 and usize == len(dex) and csize == len(dex)
data_off = lh_off + 30 + fnlen + exlen
assert data_off % 4 == 0

diff = [i for i in range(len(dex)) if dex[i] != orig_dex[i]]
body_diff = [i for i in diff if i >= 32]
print('diff byte range within dex:', min(diff), max(diff), 'body min', min(body_diff), 'method insns range:', start, end, flush=True)
assert all((8 <= i < 32) or (start <= i < end) for i in diff)

new_crc = zlib.crc32(dex) & 0xffffffff
with open(dst, 'r+b') as f:
    f.seek(data_off)
    f.write(dex)
    f.seek(lh_off + 14)
    f.write(struct.pack('<I', new_crc))

cd_data = bytearray(open(dst, 'rb').read())
pos = 0
patched_cd = 0
while True:
    pos = cd_data.find(b'PK\x01\x02', pos)
    if pos < 0:
        break
    fn_len, ex_len, cm_len = struct.unpack_from('<HHH', cd_data, pos + 28)
    fname = bytes(cd_data[pos + 46:pos + 46 + fn_len])
    if fname == b'classes2.dex':
        struct.pack_into('<I', cd_data, pos + 16, new_crc)
        patched_cd += 1
    pos += 46 + fn_len + ex_len + cm_len
assert patched_cd == 1, patched_cd
with open(dst, 'r+b') as f:
    f.seek(0)
    f.write(cd_data)
    f.truncate()

z2 = zipfile.ZipFile(dst, 'r')
assert z2.testzip() is None
for name in zf.namelist():
    if name != 'classes2.dex':
        assert z2.read(name) == zf.read(name), name
assert z2.read('classes2.dex') == bytes(dex)
raw = open(dst, 'rb').read()
assert len(raw) == len(raw_src)
out_sha = hashlib.sha256(raw).hexdigest()
print('OK patched jar sha256:', out_sha, 'size', len(raw), flush=True)
assert out_sha == EXPECTED_OUT_SHA256, f'output sha mismatch: {out_sha}'
