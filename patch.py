#!/usr/bin/env python3
"""Espgaluda II Omake Plus patcher. Mirrors index.html byte for byte.

    python patch.py              roms/espgal2.zip -> work/out/espgal2omk.zip + .mra
    python patch.py --mame       also write work/out/mame/espgal2.zip (original names)
    python patch.py --write-web  copy BUILD/DATE/CRC/MRA into index.html and the .mra
"""
import json
import re
import struct
import sys
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if not (ROOT / "index.html").exists():
    ROOT = ROOT.parent

BUILD = 1
DATE = "2026/12/5"  # system date when the build was made, no leading zeros

SOURCE_ZIP = "espgal2.zip"
OUTPUT_ZIP = "espgal2omk.zip"
MRA_NAME = "Espgaluda II Omake Plus.mra"
PROG_SRC, PROG_OUT = "espgal2_u4", "omake_u4"
FILES = [  # name, size, crc32
    ("espgal2_u4", 2097152, "2cb37c03"),
    ("u2", 138412032, "222f58c7"),
    ("u23", 4194304, "b9a10c22"),
    ("u24", 4194304, "c76b1ec4"),
]
WARNING = [
    "THIS PROJECT IS", "UNOFFICIAL AND IS NOT", "AFFILIATED WITH,", "ENDORSED BY, OR",
    "AUTHORIZED BY CAVE. ALL", "RIGHTS TO THE ORIGINAL", "GAME AND ITS ASSOCIATED",
    "INTELLECTUAL PROPERTY", "REMAIN WITH THEIR", "RESPECTIVE RIGHTS", "HOLDERS.",
]
TITLE = "NOT FOR SALE"

# Offsets: ROM = byte-swapped u4; DATA = unpacked program data (RAM 0x0C051000).
PACKED = 0x51000        # ROM: header (size, items, literal offset), flags, literals
RAM = 0x0C051000
TITLE_ROM = 0x50000     # ROM: unused zero area, holds the new title table
BOOT_DATE = 0x146364    # DATA: 20 byte string
WARN = 0x146478         # DATA: 32 byte records
WARN_PTRS = 0x20F8C0    # DATA: line pointers of the Japan warning screen
TITLE_COUNT = 0x411B2   # DATA: mov #10,r13
TITLE_X = 0x412AC       # DATA: 16.16 x of the first character
TITLE_PTR = 0x412B0     # DATA: pointer to the character table
WINDOWS = [(0x41000, 0x41C00), (0x146200, 0x147200), (0x20F800, 0x210100)]  # re-packed


def crc(data):
    return "%08x" % zlib.crc32(data)


def swap(data):
    out = bytearray(len(data))
    out[0::2], out[1::2] = data[1::2], data[0::2]
    return out


def unpack(rom):
    """Return (data, tokens, end). A token is (position, offset, length); offset 0 = literal."""
    size, items, lit = struct.unpack_from(">3I", rom, PACKED)
    out, toks = bytearray(), []
    f, p, flag = PACKED + 12, PACKED + lit, 0
    for n in range(items):
        if n % 8 == 0:
            flag = rom[f]
            f += 1
        if flag & 0x80:
            v = rom[p] << 8 | rom[p + 1]
            p += 2
            off, length = v >> 5, (v & 31) + 3
            toks.append((len(out), off, length))
            for _ in range(length):
                out.append(out[-off])
        else:
            toks.append((len(out), 0, 1))
            out.append(rom[p])
            p += 1
        flag = flag << 1 & 255
    assert len(out) == size
    return out, toks, p


def parse(data, start, end):
    """Cheapest encoding of data[start:end] (literal 9 bits, match 17 bits)."""
    n = end - start
    best = []
    for i in range(start, end):
        limit, length, off = min(34, end - i), 0, 0
        for d in range(1, min(2047, i) + 1):
            if data[i - d] != data[i] or (length and data[i - d + length] != data[i + length]):
                continue
            k = 0
            while k < limit and data[i - d + k] == data[i + k]:
                k += 1
            if k > length:
                length, off = k, d
                if k == limit:
                    break
        best.append((length, off))
    cost, pick = [0] * (n + 1), [1] * n
    for i in range(n - 1, -1, -1):
        cost[i] = cost[i + 1] + 9
        for k in range(best[i][0], 2, -1):
            if cost[i + k] + 17 < cost[i]:
                cost[i], pick[i] = cost[i + k] + 17, k
    toks, i = [], 0
    while i < n:
        k = pick[i]
        toks.append((start + i, best[i][1] if k > 1 else 0, k))
        i += k
    return toks


def pack(data, old):
    toks, i = [], 0
    for lo, hi in WINDOWS:
        while old[i][0] + old[i][2] <= lo:
            toks.append(old[i])
            i += 1
        start = old[i][0]
        while old[i][0] < hi:
            i += 1
        toks += parse(data, start, old[i][0])
    toks += old[i:]
    flags, lits = bytearray((len(toks) + 7) // 8), bytearray()
    for n, (pos, off, length) in enumerate(toks):
        if off:
            flags[n // 8] |= 0x80 >> n % 8
            lits += struct.pack(">H", off << 5 | length - 3)
        else:
            lits.append(data[pos])
    return struct.pack(">3I", len(data), len(toks), 12 + len(flags)) + flags + lits


def edit(data):
    def put(at, old, new):
        assert data[at:at + len(old)] == old, "unexpected data at %x" % at
        data[at:at + len(old)] = new

    def u32(v):
        return struct.pack(">I", v)

    y, m, d = DATE.split("/")
    boot = "%s.%s.%s B%d" % (y, m, d, BUILD)
    boot = " " * min(7, 19 - len(boot)) + boot
    put(BOOT_DATE, b"         2005.11.14\0", boot.encode().ljust(20, b"\0"))

    # Japan warning: lines go in records 1-11. Record 0 is shared with the other
    # region's screen, so it is left alone and the line pointers move down one.
    for i, text in enumerate(WARNING):
        at = WARN + (i + 1) * 32
        data[at:at + 30] = ("   " + text).ljust(30).encode()
    for i in range(12):
        target = i + 1 if i < len(WARNING) else 12
        put(WARN_PTRS + i * 4, u32(RAM + WARN + i * 32), u32(RAM + WARN + target * 32))
    footer = (" " * 10 + "%s B%d" % (DATE, BUILD)).ljust(30)
    put(WARN + 13 * 32, b"     2005/11/14.MASTER VER.   ", footer.encode())

    put(TITLE_COUNT, b"\xed\x0a", bytes([0xED, len(TITLE) - 1]))
    put(TITLE_X, u32(0x4C0000), u32(0x480000))
    put(TITLE_PTR, u32(RAM + 0x20FA18), u32(0xA0000000 + TITLE_ROM))


def patch_prog(raw):
    rom = swap(raw)
    data, toks, end = unpack(rom)
    edit(data)
    packed = pack(data, toks)
    room = end - PACKED
    assert len(packed) <= room, "packed data too large"
    rom[PACKED:end] = packed.ljust(room, b"\0")
    table = b"".join(struct.pack(">I", 0 if c == " " else 0xA1 + ord(c) - 65) for c in TITLE)
    assert not any(rom[TITLE_ROM:TITLE_ROM + len(table)])
    rom[TITLE_ROM:TITLE_ROM + len(table)] = table
    assert unpack(rom)[0] == data, "re-packed data does not match"
    return bytes(swap(rom))


def write_zip(path, parts):
    """Stored zip with a fixed timestamp, same bytes as index.html."""
    time, date = 23 << 11 | 32 << 5, 16 << 9 | 12 << 5 | 24
    body, directory, off = bytearray(), bytearray(), 0
    for name, data in parts:
        nm = name.encode()
        common = struct.pack("<5H3I2H", 20, 0, 0, time, date, zlib.crc32(data), len(data), len(data), len(nm), 0)
        body += struct.pack("<I", 0x04034B50) + common + nm + data
        directory += struct.pack("<IH", 0x02014B50, 20) + common + struct.pack("<3H2I", 0, 0, 0, 0x01800000, off) + nm
        off += 30 + len(nm) + len(data)
    end = struct.pack("<I4H2IH", 0x06054B50, 0, 0, len(parts), len(parts), len(directory), off, 0)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.write(body)
        f.write(directory)
        f.write(end)


def mra_text(text, prog_crc):
    stamp = "(%s B%d)" % (DATE, BUILD)
    text = re.sub(r"\(\d{4}/\d+/\d+ B\d*\)", stamp, text)
    return re.sub(r'<part name="(?:%s|%s)"\s+crc="[0-9a-f]{8}"/>' % (PROG_SRC, PROG_OUT),
                  '<part name="%s"  crc="%s"/>' % (PROG_OUT, prog_crc), text)


def main():
    parts = []
    with zipfile.ZipFile(ROOT / "roms" / SOURCE_ZIP) as z:
        for name, size, want in FILES:
            data = z.read(name)
            if len(data) != size or crc(data) != want:
                sys.exit("%s: wrong size or CRC" % name)
            parts.append((name, data))
    patched = patch_prog(parts[0][1])
    prog_crc = crc(patched)
    out = ROOT / "work" / "out"
    write_zip(out / OUTPUT_ZIP, [(PROG_OUT, patched)] + parts[1:])
    mra_path = ROOT / "mister" / MRA_NAME
    mra = mra_text(mra_path.read_text(encoding="utf-8"), prog_crc)
    (out / MRA_NAME).write_text(mra, encoding="utf-8", newline="\n")
    if "--mame" in sys.argv:
        write_zip(out / "mame" / SOURCE_ZIP, [(PROG_SRC, patched)] + parts[1:])
    if "--write-web" in sys.argv:
        mra_path.write_text(mra, encoding="utf-8", newline="\n")
        config = {"BUILD": BUILD, "DATE": DATE, "PROGCRC": prog_crc, "SOURCE": SOURCE_ZIP, "OUTPUT": OUTPUT_ZIP,
                  "MRANAME": MRA_NAME, "PROGOUT": PROG_OUT, "FILES": FILES, "WARNING": WARNING, "TITLE": TITLE, "MRA": mra}
        page = ROOT / "index.html"
        html, n = re.subn(r"(?m)^const C = .*;$", lambda _: "const C = %s;" % json.dumps(config), page.read_text(encoding="utf-8"))
        assert n == 1
        page.write_text(html, encoding="utf-8", newline="\n")
    print("%s crc32 %s" % (PROG_OUT, prog_crc))


if __name__ == "__main__":
    main()
