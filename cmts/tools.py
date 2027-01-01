"""Native controls and group relocation for the pinned Win64 game build."""
import struct

from . import renderer
from .catalog import CURRENT_SD, REVISIONS


def _u32(buf, at):
    return struct.unpack_from("<I", buf, at)[0]


def _redirect(buf, rva, calls):
    for site, (old, offset) in calls.items():
        target = rva + offset if rva else old
        struct.pack_into("<Bi", buf, site - 0xc00, 0xe8, target - site - 5)


def _gameplay(buf, rva, body):
    """Change only trade references. Automatic bill payment shares the original literal."""
    limit = 1e12 if rva else 1e5
    for site in (0x20a4d, 0x46d60, 0x46dd4):
        struct.pack_into("<d", buf, site - 0xc00, limit)
    target = rva + len(body) - 8 if rva else 0x344878
    for site in (0x20a69, 0x2894d, 0x29102, 0x46d4b, 0x46db8, 0x99fc3):
        struct.pack_into("<i", buf, site - 0xc00 + 4, target - site - 8)
    # Four 23px lines in the removal row, then the replacement row.
    buf[0x7b02f - 0xc00] = 98 if rva else 75


def add(data, checksum, *, version=CURRENT_SD):
    """Preserve the previous exception table and append the new unwind ranges."""
    buf = bytearray(data)
    count = struct.unpack_from("<H", buf, 0x13e)[0]
    header = 0x240 + count * 40
    if header + 40 > 0x400 or any(buf[header:header + 40]):
        raise ValueError("No room for the controls section")
    rva = _u32(buf, 0x188)
    old, size = struct.unpack_from("<II", buf, 0x1d8)
    for h in range(0x240, header, 40):
        va, raw, pos = struct.unpack_from("<III", buf, h + 12)
        if va <= old and old + size <= va + raw:
            offset = pos + old - va
            break
    else:
        raise ValueError("Invalid exception directory")
    payload = REVISIONS[version].payload
    code = bytearray(payload.CODE)
    struct.pack_into("<I", code, payload.BIAS, rva - 0x1000)
    code.extend(buf[0x190:0x194] + buf[0x1d8:0x1e0])
    table = len(code)
    code.extend(buf[offset:offset + size])
    for row in payload.UNWIND:
        code.extend(struct.pack("<III", *(rva + k for k in row)))
    if REVISIONS[version].hd:
        table = renderer.link(buf, code, rva, table)
    raw = (len(code) + 511) & ~511
    struct.pack_into("<8sIIIIIIHHI", buf, header, b".tools", len(code), rva, raw,
                     len(buf), 0, 0, 0, 0, 0x60000020)
    struct.pack_into("<H", buf, 0x13e, count + 1)
    struct.pack_into("<I", buf, 0x154, _u32(buf, 0x154) + raw)
    struct.pack_into("<I", buf, 0x188, rva + ((len(code) + 4095) & ~4095))
    struct.pack_into("<I", buf, 0x190, checksum)
    struct.pack_into("<II", buf, 0x1d8, rva + table, len(code) - table)
    # Extend the zero-filled tail of .data inside the existing page.
    struct.pack_into("<I", buf, 0x298, 0x48000)
    _redirect(buf, rva, payload.CALLS)
    if version not in (8, 9, 10, 11):
        _gameplay(buf, rva, payload.CODE)
    buf.extend(code.ljust(raw, b"\0"))
    return bytes(buf)


def strip(data, *, version=CURRENT_SD):
    count = struct.unpack_from("<H", data, 0x13e)[0] - 1
    header = 0x240 + count * 40
    rva, raw, start = struct.unpack_from("<III", data, header + 12)
    payload = REVISIONS[version].payload
    saved = start + len(payload.CODE)
    buf = bytearray(data[:start])
    buf[header:header + 40] = bytes(40)
    struct.pack_into("<H", buf, 0x13e, count)
    struct.pack_into("<I", buf, 0x154, _u32(buf, 0x154) - raw)
    struct.pack_into("<I", buf, 0x188, rva)
    buf[0x190:0x194] = data[saved:saved + 4]
    buf[0x1d8:0x1e0] = data[saved + 4:saved + 12]
    struct.pack_into("<I", buf, 0x298, 0x47484)
    if REVISIONS[version].hd:
        renderer.restore(buf)
    _redirect(buf, 0, payload.CALLS)
    if version not in (8, 9, 10, 11):
        _gameplay(buf, 0, payload.CODE)
    return bytes(buf)
