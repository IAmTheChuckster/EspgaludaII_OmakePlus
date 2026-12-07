#!/usr/bin/env python3
"""Espgaluda II Omake Plus patcher. Mirrors index.html.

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

BUILD = 9
DATE = "2026/12/8"  # system date when the build was made, no leading zeros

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
WINDOWS = [(0x14998, 0x15400), (0x1DF00, 0x1E900), (0x1F300, 0x1FE00), (0x29A00, 0x29D00), (0x2F100, 0x2FB00), (0x3DBCC, 0x3E44C), (0x41000, 0x4229C), (0x45098, 0x461E4), (0x8AC3C, 0x8B4BC), (0x8E800, 0x8F200), (0x8F800, 0x90000), (0x146200, 0x147200), (0x20F800, 0x210100)]  # re-packed

# Build 2: new SH-3 code (sources: src/menu.s, src/game.s) in unused ROM, and the pointers to it.
CODE = [(0x50100, (  # mode menu
    "2f862f964f22d02e400b0009d82dd12e61125281181163133328e00233068b01e0002802d029400be4002008893dd128"
    "6010c903620353821822633722396023c8018901e1002812c8028901e10128126982d018d41829988b00d418400b0009"
    "2998c71d8900c7246703e400e50075607560e67d366cd017400b0009d00dd40e29988900d40d400b00092998c72a8900"
    "c7216703e400e5667566e67d366cd00d400b0009d003400bd4034f2669f6000b68f600090c05bf540080808000806810"
    "0c092a700c050f000c461d840c05eca00c05b80f0c05bf7c2020202020203e204f524947494e414c2041524341444520"
    "202020202000000920202020202020204f524947494e414c204152434144452020202020200000092020202020203e20"
    "4f4d414b4520504c5553202020202020202020202000000920202020202020204f4d414b4520504c5553202020202020"
    "2020202020000009")), (0x50300, (  # Omake Plus: gem shield refill, no kakusei exit loss, gold limit 9999
    "d02160022008890a2f462f562fe64f22d01e400be50a4f266ef665f664f6d01c402b0009000900090009000900090009"
    "00090009000900090009000900090009d011600220088b02d012402b0009000be0010009000900090009000900090009"
    "d009600220088b02d00b402b0009614371746211326c930532378b0062332121000be001270f00090c050f000c068de0"
    "0c068bd00c068c000c068c6000090009")),
    (0x50400, (  # Omake Plus: bullet cancel (src/cancel.s)
    "d06e600288018901a09200092f462f562f662f762f862f962fa62fb62fc62fd62fe64f2290c0014e2118897590bd021c"
    "22288b71d06261022118896dd0610c1e90ba3f0868f3e900ea006469644f6579655feb30b0740bb7ee003e93890b60e3"
    "4008018e851a6403851c6503eb18b0670bb7aff27e01909f3f0c2aa8894c51fa5911e07c0b9eda52d052390089007a20"
    "2a92509420088b001a0168c32888893b84888801890188028b34907f028d937e32308b2f907c048ed043400b0009e100"
    "90760816e02a08b464b3644e55855686976fd042400b0009e10018171818181fe0400816e02de2010824e003808855a1"
    "e0643503890175011a51619371726211905832038b009556e0280507051ad032400b6493afc268824f266ef66df66cf6"
    "6bf66af669f668f667f666f665f664f62f862f962fa669432fb6d024402b6a530d1a61c32118892d8418880189018802"
    "8b26e05c001e88ff89229027021d93263230891d851a304830b7891962bb30238b160007851c071a305830b789103023"
    "8b0e0007021a327c32d78909900e01357a01e040390389036093400808167901afd06112000b000909e00140007cfffe"
    "008c008c01f401f4010000090c050f000c2597200002a3000c062f500c07ab6c0c050c000c37d6fc0c067dc00c094c40")),
    (0x50700, (  # Omake Plus: bullet count reset (src/bscore.s)
    "4f22d013400b00092f06d112e202631223388909901a033e233889059017003c20088901e000110142108ff0712060f6"
    "4f26000b00090009d106d007340089007120e0001101d005402b000900c401400c06ee300c050c000c37d6fc0c068450")),
    (0x50800, (  # Omake Plus: bullet slowdown (src/slow.s)
    "4f22d024400b0009d12361126203601388018f036023d1212102d0224f26000b000900092f862f962fa64f2268435985"
    "5a86d11a6012400b000920088925d118521c531d329833a84229622f4329633fe4203247891933478917654b32538b14"
    "33538b120227021a0337031a323c0447041a32478909528532984221329c1825528632a8422132ac18264f266af669f6"
    "000b68f60c070bc00c050f000c050c800c37d6fc80050824")),
    (0x50A00, (  # Omake Plus: permanent multiplier (src/hud.s)
    "4f22d012400b00092f06d412d510b0080009d411d50eb004752060f64f26000b0009504420088b00150174726141900c"
    "31038b02e001000b1502505288018b02e00015021501000b000901f4800507000c050c000c37d6fc0c37d89c00090009"
    "00090009000900090009000900090009000900090009000900090009000900094f222f862f962fa62fb62fc62fd66853"
    "69636a735bf72fb6d041400b00097f04d040600288018b4e5ce5907101ce21188949906e001c20088b45d23bd03b3c00"
    "890072207c7261c1906431038b029d62a00400095d212dd88b00ed01905c30b86b03e0203b0389006b03d0333908ec01"
    "e101e00a3d038b06ec0ae102e0643d038b01ec64e1032aa88b02d029a006380cd02a0107001a3808d026380c943db01b"
    "0009943a74013dc38b023dc8affb7401d022b011380c60c388018904880a8df0ec01afeeec0a6df66cf66bf66af669f6"
    "68f64f26000b00094f2265836693971dd017400b00092f066403d517d015400b000964f690103b038907e0002f06e502"
    "e603d012400b67b37f044f26000b000900c4014001f401f400ff30bb00f000090c0e13800c050f000c050c000c37d6fc"
    "fffa00000048000000120000000c00000c061f100c05ce58007070700c05cf5400090009000900090009000900090009"
    "0009000900090009000900090009000900090009000900090009000900090009")),
    ]
HOOKS = [
    (0x0C06F0A0, 0x0C070BC0, 0x80050800),  # bullet update lookup
    (0x0C0DF96C, 0x0C06EE30, 0x80050A00),  # bullet manager
    (0x0C0802B0, 0x0C068450, 0x80050738),  # death  # RAM address of a pointer, game routine, replacement
    (0x0C092A5C, 0x0C092A70, 0x80050100),
    (0x0C096624, 0x0C068BD0, 0x80050300),
    (0x0C096704, 0x0C068BD0, 0x80050300),
    (0x0C0967E4, 0x0C068BD0, 0x80050300),
    (0x0C0968C4, 0x0C068BD0, 0x80050300),
    (0x0C0969A4, 0x0C068BD0, 0x80050300),
    (0x0C08EC0C, 0x0C068C00, 0x80050340),
    (0x0C0659D8, 0x0C068C60, 0x80050360),
    (0x0C065BC0, 0x0C068C60, 0x80050360),
    (0x0C0960D8, 0x0C068C60, 0x80050360),
    (0x0C0DBC7C, 0x0C068C60, 0x80050360),
    # not a pointer: the start of the enemy destroy routine becomes a jump to cancel.s
    (0x0C07AB60, 0x2F862F96, 0xD001402B),
    (0x0C07AB64, 0x2FA66943, 0x00090009),
    (0x0C07AB68, 0x2FB66A53, 0x80050400),
    (0x0C0E0B44, 0x0C0E1380, 0x80050A80),  # HUD gold counter: hud.s adds the multiplier
]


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
    put(0x411C6, b"\x8b\x0b", b"\x00\x09")  # no rank lines after a coin
    for at, old, new in HOOKS:
        put(at - RAM, u32(old), u32(new))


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
    for at, code in CODE:
        code = bytes.fromhex(code)
        assert not any(rom[at:at + len(code)])
        rom[at:at + len(code)] = code
    assert unpack(rom)[0] == data, "re-packed data does not match"
    return bytes(swap(rom))


def write_zip(path, parts):
    """Deflate-compressed zip with a fixed timestamp, same layout as index.html."""
    time, date = 23 << 11 | 32 << 5, 16 << 9 | 12 << 5 | 24
    body, directory, off = bytearray(), bytearray(), 0
    for name, data in parts:
        nm = name.encode()
        z = zlib.compressobj(6, zlib.DEFLATED, -15)
        packed = z.compress(data) + z.flush()
        common = struct.pack("<5H3I2H", 20, 0, 8, time, date, zlib.crc32(data), len(packed), len(data), len(nm), 0)
        body += struct.pack("<I", 0x04034B50) + common + nm + packed
        directory += struct.pack("<IH", 0x02014B50, 20) + common + struct.pack("<3H2I", 0, 0, 0, 0x01800000, off) + nm
        off += 30 + len(nm) + len(packed)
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
                  "MRANAME": MRA_NAME, "PROGOUT": PROG_OUT, "FILES": FILES, "WARNING": WARNING, "TITLE": TITLE, "MRA": mra,
                  "CODE": CODE, "HOOKS": HOOKS, "WINDOWS": WINDOWS}
        page = ROOT / "index.html"
        html, n = re.subn(r"(?m)^const C = .*;$", lambda _: "const C = %s;" % json.dumps(config), page.read_text(encoding="utf-8"))
        assert n == 1
        page.write_text(html, encoding="utf-8", newline="\n")
    print("%s crc32 %s" % (PROG_OUT, prog_crc))


if __name__ == "__main__":
    main()
