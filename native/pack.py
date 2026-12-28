"""Pack a locally compiled controls.dll into tools531.py. Requires pefile."""
from pathlib import Path
import struct
import sys
import textwrap
import zlib
import pefile

SITES = {
    0x25e23d: (0x26feb0, 'selectMenu'),
    0x26e449: (0x26feb0, 'selectMenu'),
    0x26f1cc: (0x26feb0, 'selectMenu'),
    0x26bd15: (0x25d460, 'keyboardMenu'),
    0x26e6e9: (0x265890, 'captureKey'),
    0x25e096: (0x267620, 'keyboardTop'),
    0x25f027: (0x267620, 'keyboardTop'),
    0x28e31f: (0xc44b0, 'worldKeyDown'),
    0x28e32a: (0x28dc10, 'keyDown'),
    0x28e40e: (0x28dc10, 'keyUp'),
    0x69fdc: (0x24fe0, 'hoverFrame'),
    0x257f5: (0x2b300, 'facility'),
    0xe4962: (0x291e00, 'direction'),
    0x7528e: (0xe48f0, 'cameraUpdate'),
    0xf95e8: (0x294bf0, 'pauseLabel'),
    0xf963d: (0x70e0, 'settings'),
    0x25434: (0x3c0d0, 'settingsClick'),
    0xcaf1c: (0xaed70, 'staffEntry'),
    0x2ad14: (0x21070, 'selectEntry'),
}


def pack(path):
    dll = pefile.PE(str(path))
    assert not hasattr(dll, 'DIRECTORY_ENTRY_IMPORT')
    assert not hasattr(dll, 'DIRECTORY_ENTRY_BASERELOC')
    rd = dll.sections[1]
    assert rd.Name.rstrip(b'\0') == b'.rdata'
    code = bytearray(dll.get_memory_mapped_image()[0x1000:rd.VirtualAddress + rd.Misc_VirtualSize])
    exports = {s.name.decode(): s.address - 0x1000 for s in dll.DIRECTORY_ENTRY_EXPORT.symbols}
    entries = []
    for e in dll.DIRECTORY_ENTRY_EXCEPTION:
        r = e.struct
        entries.append(tuple(k - 0x1000 for k in (r.BeginAddress, r.EndAddress, r.UnwindData)))
    # Leaf adapters pass the caller's SDL event in r8 (rbp down, rdi up).
    for name, source in [('worldKeyDown', 0xe8), ('keyDown', 0xe8), ('keyUp', 0xf8)]:
        at = len(code)
        code.extend(struct.pack('<BBBBi', 0x49, 0x89, source, 0xe9, exports[name] - at - 8))
        exports[name] = at
    # Menu::onKeyDown keeps SDL_Event in r14. Supply it as argument two.
    at = len(code)
    code.extend(struct.pack('<BBBBi', 0x4c, 0x89, 0xf2, 0xe9, exports['captureKey'] - at - 8))
    exports['captureKey'] = at
    code.extend(bytes(-len(code) % 4))
    marker = struct.pack('<I', 0x1234abcd)
    assert code.count(marker) == 1
    lines = [f'BIAS = {code.index(marker):#x}', 'CALLS = {']
    for site, (original, name) in SITES.items():
        lines.append(f'    {site:#x}: ({original:#x}, {exports[name]:#x}),  # {name}')
    lines.extend(['}', 'UNWIND = ['])
    for row in entries:
        lines.append('    (%#x, %#x, %#x),' % row)
    lines.extend([']', 'CODE = zlib.decompress(bytes.fromhex('])
    lines.extend('    "' + h + '"' for h in textwrap.wrap(zlib.compress(code, 9).hex(), 90))
    lines.append('))')
    return '\n'.join(lines)


if __name__ == '__main__':
    target = Path(__file__).resolve().parents[1] / 'tools531.py'
    src = target.read_text(encoding='utf-8')
    new = src.split('# BEGIN GENERATED')[0] + '# BEGIN GENERATED\n' + pack(sys.argv[1])
    new += '\n# END GENERATED' + src.split('# END GENERATED')[1]
    target.write_text(new, encoding='utf-8', newline='\n')
