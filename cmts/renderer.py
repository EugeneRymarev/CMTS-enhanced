"""Link the HD renderer into the existing .tools section for CMTS 5.3.1."""
import struct

from .payloads.renderer import BIAS, CODE, EXPORTS, UNWIND

SDL = (
    ('dimensions', 0x2c81bd, 0x33e3a0),
    ('draw', 0x2c81c3, 0x33e668),
    ('drawEx', 0x2c821d, 0x33e5f0),
    ('release', 0x2c82fb, 0x33e4c0),
    ('tint', 0x2c81e7, 0x33e638),
    ('opacity', 0x2c81ed, 0x33e630),
    ('blendMode', 0x2c82ef, 0x33e4d0),
)


def _branch(site, target, opcode=0xe9):
    return struct.pack('<Bi', opcode, target - site - 5)


def _sites():
    yield 0x17b030, bytes.fromhex('41bd06000000')
    yield 0x7914c, bytes.fromhex('f20f2cd633c0')
    yield 0x299c5d, _branch(0x299c5d, 0x2c83df, 0xe8)
    for _, site, iat in SDL:
        yield site, b'\xff\x25' + struct.pack('<i', iat - site - 6)


def restore(buf):
    for site, original in _sites():
        buf[site - 0xc00:site - 0xc00 + len(original)] = original


def link(buf, section, start, table):
    """Retain the previous exception entries, then append the renderer entries."""
    previous = section[table:]
    section.extend(bytes(-len(section) % 4096))
    base = start + len(section)
    blob = bytearray(CODE)
    struct.pack_into('<I', blob, BIAS, base - 0x1000)
    # Cache animation frames during a room draw. Preserve the normal lookup on a miss.
    fan = base + len(blob)
    blob.extend(bytes.fromhex('488b4c2468488b4930f20f2cd6448b44245c4c8d4d80'))
    blob.extend(_branch(base + len(blob), base + EXPORTS['frameSprite'], 0xe8))
    blob.extend(bytes.fromhex('4885c0740b4889c34531ed'))
    blob.extend(_branch(base + len(blob), 0x7950e))
    blob.extend(bytes.fromhex('f20f2cd631c0'))
    blob.extend(_branch(base + len(blob), 0x79152))
    load = base + len(blob)
    blob.extend(bytes.fromhex('4989f8'))  # texture record in RDI
    blob.extend(_branch(load + 3, base + EXPORTS['loadAtlas']))
    targets = {0x17b030: 0x17b42f, 0x7914c: fan, 0x299c5d: load}
    targets.update({site: base + EXPORTS[name] for name, site, _ in SDL})
    for site, original in _sites():
        offset = site - 0xc00
        if buf[offset:offset + len(original)] != original:
            raise ValueError(f'Unexpected renderer site {site:#x}')
        call = _branch(site, targets[site], 0xe8 if site == 0x299c5d else 0xe9)
        buf[offset:offset + len(original)] = call.ljust(len(original), b'\x90')
    section.extend(blob)
    section.extend(bytes(-len(section) % 4))
    table = len(section)
    section.extend(previous)
    for row in UNWIND:
        section.extend(struct.pack('<III', *(base + k for k in row)))
    return table
