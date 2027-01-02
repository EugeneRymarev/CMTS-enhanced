"""Package a locally compiled controls DLL for SD or HD. Requires pefile."""
from pathlib import Path
import struct
import argparse
import textwrap
import zlib
import pefile

SITES = {
    0x43490: (0x6e90,'roomDimensions'),
    0x83ebb: (0x796a0,'drawMotors'),
    0x83d0f: (0x1a4690,'drawItemFrame'),
    0x83e47: (0x1a4690,'drawItemFrame'),
    0xc475b: (0x24fe0,'areaClick'),
    0xc47bb: (0x24fe0,'areaClick'),
    0x99221: (0x2c8211,'wheelIcon'),
    0xc5935: (0xaf530,'zoomMore'),
    0x69623: (0x75110,'mapDraw'),
    0x69659: (0x7df10,'heatDraw'),
    0x76176: (0x1cc300, 'drawPreview'),
    0x286d9: (0x46d20, 'maximum'),
    0x297b3: (0x46d20, 'maximum'),
    0x25778: (0x41400, 'storageAction'),
    0x41877: (0x48310, 'takeWorn'),
    0xb86f2: (0xf2630, 'findWorn'),
    0xb7195: (0xf2630, 'findWorn'),
    0xb6c65: (0xf2630, 'findWorn'),
    0xb6dba: (0xf2630, 'findWorn'),
    0x75632: (0x995f0, 'areaCursor'),
    0x757a2: (0x995f0, 'areaCursor'),
    0x760c3: (0x995f0, 'areaCursor'),
    0x760f1: (0x995f0, 'areaCursor'),
    0x9a02c: (0x233690, 'tradeAmount'),
    0x1af4ff: (0x1af3a0, 'resetCandidates'),
    0xfaa0d: (0x68cb0, 'resultButton'),
    0xfaa96: (0x68cb0, 'resultButton'),
    0xfab64: (0x68cb0, 'resultButton'),
    0xfac16: (0x68cb0, 'resultButton'),
    0x28d8d1: (0xa44d0, 'loadGame'),
    0x3b241: (0xe0e00, 'scenario'),
    0x3c001: (0xe0e00, 'scenario'),
    0x47d08: (0xb86a0, 'repeatComponent'),
    0x43f08: (0xb86a0, 'repeatFloor'),
    0x28e626: (0xc5610, 'wheel'),
    0x9c4ce: (0x71170, 'coinInfo'),
    0x1abbfc: (0x294bf0, 'searchCaption'),
    0x1a50bb: (0x1a5190, 'candidate'),
    0x85d2d: (0x15fb90, 'progress'),
    0x85dde: (0x233890, 'estimate'),
    0x2ef38: (0xb6b70, 'repeatPlace'),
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
    # World::onMouseActionUI keeps World in rsi. Pass it as argument 4.
    at = len(code)
    code.extend(struct.pack('<BBBBi', 0x49, 0x89, 0xf1, 0xe9, exports['roomDimensions'] - at - 8))
    exports['roomDimensions'] = at
    # Leaf adapters pass the caller's SDL event in r8 (rbp down, rdi up).
    for name, source in [('worldKeyDown', 0xe8), ('keyDown', 0xe8), ('keyUp', 0xf8)]:
        at = len(code)
        code.extend(struct.pack('<BBBBi', 0x49, 0x89, source, 0xe9, exports[name] - at - 8))
        exports[name] = at
    # Menu::onKeyDown keeps SDL_Event in r14. Supply it as argument two.
    at = len(code)
    code.extend(struct.pack('<BBBBi', 0x4c, 0x89, 0xf2, 0xe9, exports['captureKey'] - at - 8))
    exports['captureKey'] = at
    # HRUI::drawSkillFilter keeps the panel in RDI.
    at = len(code)
    code.extend(struct.pack('<BBBBi', 0x49, 0x89, 0xf9, 0xe9, exports['searchCaption'] - at - 8))
    exports['searchCaption'] = at
    # drawFacility keeps the camera in R12 just before drawing cursor corners.
    at = len(code)
    code.extend(struct.pack('<BBBBi', 0x4c, 0x89, 0xe2, 0xe9, exports['drawPreview'] - at - 8))
    exports['drawPreview'] = at
    at=len(code)
    code.extend(bytes.fromhex("4989d84d89e1e9")+struct.pack('<i',exports['wheelIcon']-at-11))
    exports['wheelIcon']=at
    code.extend(bytes(-len(code) % 8))
    code.extend(struct.pack('<d', 1e12))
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dll', type=Path)
    parser.add_argument('--hd', action='store_true', help='Use the HD build with CMTS_HD defined')
    parser.add_argument('--check', action='store_true', help='Compare without changing files')
    args = parser.parse_args()
    name = 'controls_hd.py' if args.hd else 'controls_sd.py'
    target = Path(__file__).resolve().parents[1] / 'cmts' / 'payloads' / name
    src = target.read_text(encoding='utf-8')
    begin, end = '# BEGIN GENERATED\n', '\n# END GENERATED'
    if src.count(begin) != 1 or src.count(end) != 1 or src.index(begin) >= src.index(end):
        raise SystemExit(f'Invalid generation markers in {name}')
    result = src.split(begin)[0] + begin + pack(args.dll) + end + src.split(end)[1]
    if args.check:
        if result != src:
            raise SystemExit(f'Compiled controls differ from {name}')
        print(f'Verified {name}')
    else:
        target.write_text(result, encoding='utf-8', newline='\n')
