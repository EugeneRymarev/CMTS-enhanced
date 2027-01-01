"""Build-specific edits for Crypto Miner Tycoon Simulator 5.3.1 (Windows x64).

The input and the expected output are both pinned. Offsets in the code listings
are RVAs. Only new routines, constants and instructions are included here.
"""
import hashlib
import struct

import cases531
import tools531
import legacy018
import legacy019
import legacy0110
import legacy0111
import legacy0112
import legacy0113
import legacy0114
import legacy0115
import legacy0116
import legacy0117
import legacy0118
import planner_hd
import legacy_fill_sd
import legacy_fill_hd
import legacy_empty_sd
import legacy_empty_hd
import legacy_sample_sd
import legacy_sample_hd
import legacy_plan_sd
import legacy_plan_hd

ORIGINAL = "original"
TEXT = "text"
GARAGE = "garage"
UI = "ui"
ALL = "all"
FULL_017 = "v017"
TOOLS = "tools"
POWER = "power"
CASES = "cases"
PREVIOUS = "v013"
LEGACY = "v4"
OLD_GARAGE = "garage-v5"
OLD_ALL = "all-v5"
MODES = (TEXT, GARAGE, ALL, POWER, CASES, TOOLS)
# Preserve each recognized UI revision when adding just the power controls.
WITH_POWER = {
    ORIGINAL: POWER, TEXT: "text-power", GARAGE: "garage-power", UI: PREVIOUS,
    LEGACY: "v4-power", OLD_GARAGE: "garage-v5-power", OLD_ALL: "all-v5-power",
}
WITHOUT_POWER = {v: k for k, v in WITH_POWER.items()}

SHA256 = {
    ORIGINAL: "f0433ec164f4e89c424810ebf31e2a9746acce255fdc1ea42d1ee983f2be21e7",
    TEXT: "f54ac68e183022e913b23a16e27c854078a557f4e889a3f694610ad87fcca896",
    GARAGE: "29cd459ca0f2b292c9897c00839ba309a8646a869a7ba3d829bc9841ce57e183",
    UI: "6a3b785e6a88ef7531b06972035afb86c5728d192f29da167fa0d04dcc1cedc4",
    OLD_GARAGE: "f648f31a5210e6ae2e1a1b71048718781ae2fb0252850bf347fd00b9c31071b3",
    OLD_ALL: "ee349aeaa3e7d9e85e971d24a6bfd1562d37653e8aeb5e41691efedf6b46eb3c",
    LEGACY: "9ea7e02cb2b52f10935488646be8e6dac3d84d1f732936c695f72f849823fe81",
    WITH_POWER[ORIGINAL]: "1dc93a3906706662b71eed425aee27276d0539a32a7dad097b9bbe9232047e22",
    WITH_POWER[TEXT]: "ade86c1fcce70d6ac1819e985cda2d26a48864279063fd1c9328fde6048232c2",
    WITH_POWER[LEGACY]: "71466b21d372a4522093006fe59bd44af165d89e5feeaeb4dc596d7f5b5202f5",
    WITH_POWER[OLD_GARAGE]: "129f7b218eb7bb920bc014dcc854faaedc1dc3990e5472213a3390fc63d083dd",
    WITH_POWER[OLD_ALL]: "bbf5aa050ab49d732bd9343784b0f7adc21488404f0a979808383626b51a0dca",
    WITH_POWER[GARAGE]: "76a3fa400ac844eb04dd05daf8fd34093a006f4d8938ee2789c604bc87b54b4d",
    WITH_POWER[UI]: "57d83e1f230e7405e24fcfbaf08ff24537839878f63c4d4ae2905e6588535a39",
}
# The cases section can be added to any earlier image, including legacy garage builds.
WITH_CASES = {
    key: FULL_017 if key == PREVIOUS else CASES if key == ORIGINAL else key + "-cases"
    for key in SHA256
}
# Preserve earlier transfer rules when adding unrelated features.
OLD_CASES = {k: k + "-cases-v014" for k in WITH_CASES}
STRICT_CASES = {k: k + "-cases-v015" for k in WITH_CASES}
PARTIAL_BOARDS = {k: k + "-cases-v016" for k in WITH_CASES}
TRANSFER_VERSIONS = (
    (17, WITH_CASES, cases531.RESULTS),
    (16, PARTIAL_BOARDS, cases531.RESULTS_016),
    (15, STRICT_CASES, cases531.RESULTS_015),
    (14, OLD_CASES, cases531.OLD_RESULTS),
)
WITHOUT_CASES = {v: k for _, mapping, _ in TRANSFER_VERSIONS for k, v in mapping.items()}
for _, mapping, catalog in TRANSFER_VERSIONS:
    SHA256.update({mapping[k]: result[0] for k, result in catalog.items()})

WITH_TOOLS = {
    k: ALL if k == FULL_017 else TOOLS if k == ORIGINAL else k + "-tools"
    for k in SHA256
}
OLD_TOOLS = {k: k + "-tools-v018" for k in WITH_TOOLS}
FIXED_TOOLS = {k: k + "-tools-v019" for k in WITH_TOOLS}
REMAPPED_TOOLS = {k: k + "-tools-v0110" for k in WITH_TOOLS}
RESET_TOOLS = {k: k + "-tools-v0111" for k in WITH_TOOLS}
AREA_TOOLS = {k: k + "-tools-v0112" for k in WITH_TOOLS}
ROTATE_TOOLS = {k: k + "-tools-v0113" for k in WITH_TOOLS}
LIMIT_TOOLS = {k: k + "-tools-v0114" for k in WITH_TOOLS}
CELL_TOOLS = {k: k + "-tools-v0115" for k in WITH_TOOLS}
PREVIEW_TOOLS = {k: k + "-tools-v0116" for k in WITH_TOOLS}
HD_TOOLS = {k: k + "-tools-v0117" for k in WITH_TOOLS}
SD_TOOLS = {k: k + "-tools-v0118" for k in WITH_TOOLS}
HD_PLANNER = {k: k + "-tools-v0119-hd" for k in WITH_TOOLS}
ROOM_PLAN_SD = {k: k + "-tools-room-plan-sd" for k in WITH_TOOLS}
ROOM_PLAN_HD = {k: k + "-tools-room-plan-hd" for k in WITH_TOOLS}
SAMPLE_SD = {k: k + "-tools-sample-sd" for k in WITH_TOOLS}
SAMPLE_HD = {k: k + "-tools-sample-hd" for k in WITH_TOOLS}
EMPTY_SD = {k: k + "-tools-empty-sd" for k in WITH_TOOLS}
EMPTY_HD = {k: k + "-tools-empty-hd" for k in WITH_TOOLS}
FILL_SD = {k: k + "-tools-fill-sd" for k in WITH_TOOLS}
FILL_HD = {k: k + "-tools-fill-hd" for k in WITH_TOOLS}
TOOL_VERSIONS = (
    ("19 HD", HD_PLANNER, planner_hd.RESULTS),
    (19, WITH_TOOLS, tools531.RESULTS),
    ("19-dev.4 HD", FILL_HD, legacy_fill_hd.RESULTS),
    ("19-dev.4 SD", FILL_SD, legacy_fill_sd.RESULTS),
    ("19-dev.3 HD", EMPTY_HD, legacy_empty_hd.RESULTS),
    ("19-dev.3 SD", EMPTY_SD, legacy_empty_sd.RESULTS),
    ("19-dev.2 HD", SAMPLE_HD, legacy_sample_hd.RESULTS),
    ("19-dev.2 SD", SAMPLE_SD, legacy_sample_sd.RESULTS),
    ("19-dev HD", ROOM_PLAN_HD, legacy_plan_hd.RESULTS),
    ("19-dev SD", ROOM_PLAN_SD, legacy_plan_sd.RESULTS),
    (18, SD_TOOLS, legacy0118.RESULTS),
    (17, HD_TOOLS, legacy0117.RESULTS),
    (16, PREVIEW_TOOLS, legacy0116.RESULTS),
    (15, CELL_TOOLS, legacy0115.RESULTS),
    (14, LIMIT_TOOLS, legacy0114.RESULTS),
    (13, ROTATE_TOOLS, legacy0113.RESULTS),
    (12, AREA_TOOLS, legacy0112.RESULTS),
    (11, RESET_TOOLS, legacy0111.RESULTS),
    (10, REMAPPED_TOOLS, legacy0110.RESULTS),
    (9, FIXED_TOOLS, legacy019.RESULTS),
    (8, OLD_TOOLS, legacy018.RESULTS),
)
WITHOUT_TOOLS = {v: k for _, mapping, _ in TOOL_VERSIONS for k, v in mapping.items()}
TOOL_REVISION = {v: rev for rev, mapping, _ in TOOL_VERSIONS for v in mapping.values()}
for _, mapping, catalog in TOOL_VERSIONS:
    SHA256.update({mapping[k]: result[0] for k, result in catalog.items()})

# PE checksum of each deterministic result. A changed byte fails SHA-256 verification.
CHECKSUM = {TEXT: 0x42834E, GARAGE: 0x431721, UI: 0x42876F}
POWER_CHECKSUM = {
    WITH_POWER[ORIGINAL]: 0x42F620,
    WITH_POWER[TEXT]: 0x42666E,
    WITH_POWER[LEGACY]: 0x42D823,
    WITH_POWER[OLD_GARAGE]: 0x4220FF,
    WITH_POWER[OLD_ALL]: 0x42914C,
    WITH_POWER[GARAGE]: 0x42E12D,
    WITH_POWER[UI]: 0x42517B,
}
ORIGINAL_SIZE = 0x421200
LAYOUT = 0x45C000
GRID = 0x45D000
VIEW = 0x45C0D0
BADGE = 0x45C3E0
DIGITS = 0x45C630
UNWIND = 0x45C7D0


def identify(data):
    digest = hashlib.sha256(data).hexdigest()
    return next((name for name, known in SHA256.items() if known == digest), None)


def base_state(state):
    state = WITHOUT_TOOLS.get(state, state)
    state = WITHOUT_CASES.get(state, state)
    return WITHOUT_POWER.get(state, state)


def combine(*states):
    """Union of enabled features, retaining an older garage until upgraded."""
    base = _combine_features(*(WITHOUT_TOOLS.get(s, s) for s in states))
    # Keep an existing HD installation on the HD branch when upgrading tools.
    revisions = {TOOL_REVISION.get(s) for s in states}
    if 19 in revisions and any(map(tools531.uses_hd, revisions)):
        return HD_PLANNER[base]
    for rev, mapping, _ in TOOL_VERSIONS:
        if rev in revisions:
            return mapping[base]
    return base


def _combine_features(*states):
    base = _combine_ui(*(base_state(s) for s in states))
    if any(WITHOUT_CASES.get(s, s) in WITHOUT_POWER for s in states):
        base = WITH_POWER[base]
    for _, mapping, _ in TRANSFER_VERSIONS:
        if any(s in mapping.values() for s in states):
            return mapping[base]
    return base


def _combine_ui(*states):
    """Keep the newest requested or installed garage revision and any text fixes."""
    if not states or any(s not in SHA256 for s in states):
        raise ValueError("Unknown state")
    garage = GARAGE in states or UI in states
    text = any(s in (TEXT, UI, OLD_ALL, LEGACY) for s in states)
    if garage:
        return UI if text else GARAGE
    if OLD_GARAGE in states or OLD_ALL in states:
        return OLD_ALL if text else OLD_GARAGE
    if LEGACY in states:
        return LEGACY
    return TEXT if text else ORIGINAL


def _write_code(buf, rva, code):
    offset = rva - 0x1000 + 0x400  # .text
    buf[offset:offset + len(code)] = code


def _call(buf, site, target, width=5):
    instruction = struct.pack("<Bi", 0xE8, target - site - 5)
    _write_code(buf, site, instruction.ljust(width, b"\x90"))


def _section(buf, offset, name, size, rva, raw_size, raw_offset, flags):
    struct.pack_into("<8sIIIIIIHHI", buf, offset, name, size, rva, raw_size,
                     raw_offset, 0, 0, 0, 0, flags)


def _add_text(buf):
    for site, new_bytes in TEXT_EDITS.items():
        _write_code(buf, site, new_bytes)
    for site, destination in TEXT_CALLS.items():
        _call(buf, site, destination)
    buf[ORIGINAL_SIZE:ORIGINAL_SIZE + len(TEXT_ROUTINES)] = TEXT_ROUTINES


def build(data, request):
    """Return the original bytes unchanged on a no-op. No file I/O."""
    current = identify(data)
    if current is None or request not in MODES:
        raise ValueError("Unsupported game build or patch selection")
    target = combine(current, request)
    if target == current:
        return data
    return build_target(data, target)


def build_target(data, target):
    """Assemble a verified union, including features retained from an output."""
    current = identify(data)
    if current is None or target not in SHA256 or combine(current, target) != target:
        raise ValueError("Unsupported feature combination")
    if current == target:
        return data
    wanted = target
    target = WITHOUT_TOOLS.get(target, target)
    if current in WITHOUT_TOOLS:
        data = tools531.strip(data, version=TOOL_REVISION[current])
        current = WITHOUT_TOOLS[current]
        if identify(data) != current:
            raise ValueError("Controls base verification failed")
    if current in WITHOUT_CASES:
        data = cases531.strip(data)
        current = WITHOUT_CASES[current]
        if identify(data) != current:
            raise ValueError("Base verification failed")
    requested = target
    target = WITHOUT_CASES.get(target, target)
    ui = base_state(target)
    if ui == base_state(current):
        buf = bytearray(data)
    elif ui == OLD_ALL and base_state(current) == OLD_GARAGE:
        buf = bytearray(data)
        _add_text(buf)
        struct.pack_into("<I", buf, 0x190, 0x42C610)
    elif ui in (TEXT, GARAGE, UI):
        buf = _build_ui(data, ui)
    else:
        raise ValueError("Missing legacy garage input")
    if target in WITHOUT_POWER:
        _add_power(buf, target)
    if identify(buf) != target:
        raise ValueError("Output verification failed")
    if requested in WITHOUT_CASES:
        revision, _, catalog = next(
            entry for entry in TRANSFER_VERSIONS if entry[1][target] == requested
        )
        buf = cases531.add(buf, catalog[target][1], revision=revision)
        if identify(buf) != requested:
            raise ValueError("Case transfer verification failed")
    if wanted in WITHOUT_TOOLS:
        revision = TOOL_REVISION[wanted]
        catalog = next(c for v, _, c in TOOL_VERSIONS if v == revision)
        buf = tools531.add(buf, catalog[requested][1], version=revision)
        if identify(buf) != wanted:
            raise ValueError("Controls verification failed")
    return bytes(buf)


def _build_ui(data, target):
    text = target in (TEXT, UI)
    garage = target in (GARAGE, UI)
    # Keep the same code RVAs for every combination. Garage-only leaves the
    # text area zeroed. Rebuild the extension rather than appending it twice.
    raw_size = 2048 if garage else 512
    buf = bytearray(data[:ORIGINAL_SIZE])
    buf.extend(bytes(raw_size))
    struct.pack_into("<H", buf, 0x13E, 9 if garage else 8)  # NumberOfSections
    struct.pack_into("<I", buf, 0x154, 0x33C400 + raw_size)  # SizeOfCode
    struct.pack_into("<I", buf, 0x188, 0x562000 if garage else GRID)  # SizeOfImage
    struct.pack_into("<I", buf, 0x190, CHECKSUM[target])
    _section(buf, 0x358, b".layout", UNWIND + 8 - LAYOUT if garage else 196, LAYOUT,
             raw_size, ORIGINAL_SIZE, 0x60000020)  # read + execute

    def put(rva, code):
        start = ORIGINAL_SIZE + rva - LAYOUT
        buf[start:start + len(code)] = code

    if text:
        _add_text(buf)

    if garage:
        _section(buf, 0x380, b".grid", 0x104020, GRID, 0, 0, 0xC0000080)
        struct.pack_into("<I", buf, 0x15C, 0x104200)  # uninitialized data
        # Extend the exception directory and .pdata with one entry for the
        # badge routine's 0x68-byte stack frame. The view builder is a leaf.
        struct.pack_into("<I", buf, 0x1DC, 0x115D4)
        struct.pack_into("<I", buf, 0x2C0, 0x115D4)
        struct.pack_into("<III", buf, 0x4103C8, BADGE, BADGE + len(DRAW_COUNT), UNWIND)
        _call(buf, 0xEC9D5, VIEW, 7)
        _call(buf, 0xED595, BADGE, 6)
        put(VIEW, GROUP_ITEMS)
        put(BADGE, DRAW_COUNT)
        put(DIGITS, NUMBER_STROKES)
        put(UNWIND, bytes.fromhex("0104010004c20000"))

    return buf


def _add_power(buf, target):
    """Add a separate group of controls to the Software and mining screen."""
    ui = base_state(target)
    raw_size = 3072
    buf.extend(bytes(ORIGINAL_SIZE + raw_size - len(buf)))
    if ui == ORIGINAL:
        struct.pack_into("<H", buf, 0x13E, 8)
        struct.pack_into("<I", buf, 0x188, GRID)
    _section(buf, 0x358, b".layout", POWER_UNWIND + 8 - LAYOUT, LAYOUT,
             raw_size, ORIGINAL_SIZE, 0x60000020)
    struct.pack_into("<I", buf, 0x154, 0x33C400 + raw_size)
    struct.pack_into("<I", buf, 0x190, POWER_CHECKSUM[target])
    for site, address in POWER_CALLS.items():
        _call(buf, site, address)
    # The existing garage badge owns the first additional exception record.
    size = 0x115C8 if ui in (ORIGINAL, TEXT) else 0x115D4
    for addr, code, frame in POWER_CODE:
        pos = ORIGINAL_SIZE + addr - LAYOUT
        buf[pos:pos + len(code)] = code
        if frame:
            struct.pack_into("<III", buf, 0x3FEE00 + size, addr, addr + len(code), POWER_UNWIND)
            size += 12
    struct.pack_into("<I", buf, 0x1DC, size)
    struct.pack_into("<I", buf, 0x2C0, size)


# Fixed-width edits. Shorter instructions are padded to the existing boundaries.
TEXT_EDITS = {
    # Phone contacts, unread row and messages. Both screens use the chat key.
    0x14A701: bytes.fromhex("48c744245804000000c744244863686174c644244c00").ljust(39, b"\x90"),
    0x14A7DE: bytes.fromhex("48c744245804000000c74424487468696ec644244c00").ljust(36, b"\x90"),
    0x14A777: bytes.fromhex("b809000000").ljust(11, b"\x90"),
    0x14AA37: bytes.fromhex("b809000000").ljust(11, b"\x90"),
    0x14AA73: bytes.fromhex("83c22a"),
    0x14D6B5: bytes.fromhex("48c7458804000000c744247863686174c6458000").ljust(36, b"\x90"),
    # Rig assembly button, padding and case icon clearance.
    0x6BC2B: bytes.fromhex("83c0e8"),
    0x6BC42: bytes.fromhex("8d4218"),
    0x6C14B: bytes.fromhex("4183e84e"),
}

TEXT_CALLS = {
    0x6BAB6: 0x45C001,   # cart label
    0x13DEF2: 0x45C00C,  # floor description
    0x88D69: 0x45C038,   # research column width
    0x88E36: 0x45C047,   # prerequisites
    0x892AA: 0x45C047,   # unlocked technologies
    0x890A6: 0x45C065,   # enables label
    0x88AA5: 0x45C077,   # type width
    0x88DA4: 0x45C098,   # type row height
    0x82BED: 0x45C0AA,   # scenario prompt
}


TEXT_ROUTINES = bytes.fromhex(
    "90"                      # 45C000  nop
    # cart
    "41b87a000000"            # 45C001  mov r8d, 0x7a
    "e9e48be3ff"              # 45C007  jmp 0x294bf0
    # floor
    "4c8b542458"              # 45C00C  mov r10, qword ptr [rsp + 0x58]
    "458b82cc000000"          # 45C011  mov r8d, dword ptr [r10 + 0xcc]
    "4181e83e010000"          # 45C018  sub r8d, 0x13e
    "452b422c"                # 45C01F  sub r8d, dword ptr [r10 + 0x2c]
    "452b422c"                # 45C023  sub r8d, dword ptr [r10 + 0x2c]
    "b878000000"              # 45C027  mov eax, 0x78
    "4139c0"                  # 45C02C  cmp r8d, eax
    "440f4cc0"                # 45C02F  cmovl r8d, eax
    "e9b88be3ff"              # 45C033  jmp 0x294bf0
    # columns
    "8d0452"                  # 45C038  lea eax, [rdx + rdx*2]
    "3b45b0"                  # 45C03B  cmp eax, dword ptr [rbp - 0x50]
    "7e02"                    # 45C03E  jle 0x45c042
    "31d2"                    # 45C040  xor edx, edx
    "e90904deff"              # 45C042  jmp 0x23c450
    # skill
    "448b45b0"                # 45C047  mov r8d, dword ptr [rbp - 0x50]
    "442b442458"              # 45C04B  sub r8d, dword ptr [rsp + 0x58]
    "4183e816"                # 45C050  sub r8d, 0x16
    "b830000000"              # 45C054  mov eax, 0x30
    "4139c0"                  # 45C059  cmp r8d, eax
    "440f4cc0"                # 45C05C  cmovl r8d, eax
    "e98b8be3ff"              # 45C060  jmp 0x294bf0
    # enables
    "4439694c"                # 45C065  cmp dword ptr [rcx + 0x4c], r13d
    "7e07"                    # 45C069  jle 0x45c072
    "8b4150"                  # 45C06B  mov eax, dword ptr [rcx + 0x50]
    "0144244c"                # 45C06E  add dword ptr [rsp + 0x4c], eax
    "e96987e3ff"              # 45C072  jmp 0x2947e0
    # type get
    "8b45b0"                  # 45C077  mov eax, dword ptr [rbp - 0x50]
    "69c0aa000000"            # 45C07A  imul eax, eax, 0xaa
    "c1e808"                  # 45C080  shr eax, 8
    "83e810"                  # 45C083  sub eax, 0x10
    "41b830000000"            # 45C086  mov r8d, 0x30
    "4439c0"                  # 45C08C  cmp eax, r8d
    "440f4fc0"                # 45C08F  cmovg r8d, eax
    "e9588be3ff"              # 45C093  jmp 0x294bf0
    # type height
    "8b4150"                  # 45C098  mov eax, dword ptr [rcx + 0x50]
    "412b4650"                # 45C09B  sub eax, dword ptr [r14 + 0x50]
    "7e04"                    # 45C09F  jle 0x45c0a5
    "0144244c"                # 45C0A1  add dword ptr [rsp + 0x4c], eax
    "e93687e3ff"              # 45C0A5  jmp 0x2947e0
    # map hint
    "83792001"                # 45C0AA  cmp dword ptr [rcx + 0x20], 1
    "750f"                    # 45C0AE  jne 0x45c0bf
    "80b99821000000"          # 45C0B0  cmp byte ptr [rcx + 0x2198], 0
    "7506"                    # 45C0B7  jne 0x45c0bf
    "b828000000"              # 45C0B9  mov eax, 0x28
    "c3"                      # 45C0BE  ret
    "e90cc5c5ff"              # 45C0BF  jmp 0xb85d0
)


# ShopDraw::drawItems. Rebuild a temporary vector in first-seen order for
# World + 0x7F8 (garage) only. Scratch memory at GRID holds the vector, item
# pointers (+0x20), counts (+0x80020), links (+0xC0020) and 4096 bucket heads
# (+0x100020). A full table falls back to the native list. Nonempty containers
# and items with additional state bypass matching. Compare UTF-8 names after
# dropping a trailing ASCII " #<digits>" only when a nonempty base remains.
# Ignore purchase batch (+0x128). Only zero wear (+0x20, signed zero
# allowed) enters the hash table. Worn units always get their own cell.

GROUP_ITEMS = bytes.fromhex(
    "4989c4"                  # 45C0D0  mov r12, rax
    "488b4d10"                # 45C0D3  mov rcx, qword ptr [rbp + 0x10]
    "4881c1f8070000"          # 45C0D7  add rcx, 0x7f8
    "483b4e18"                # 45C0DE  cmp rcx, qword ptr [rsi + 0x18]
    "0f85c3020000"            # 45C0E2  jne 0x45c3ab
    "488b10"                  # 45C0E8  mov rdx, qword ptr [rax]
    "488b4808"                # 45C0EB  mov rcx, qword ptr [rax + 8]
    "48894c2410"              # 45C0EF  mov qword ptr [rsp + 0x10], rcx
    "4829d1"                  # 45C0F4  sub rcx, rdx
    "4883f908"                # 45C0F7  cmp rcx, 8
    "0f82aa020000"            # 45C0FB  jb 0x45c3ab
    "f6c107"                  # 45C101  test cl, 7
    "0f85a1020000"            # 45C104  jne 0x45c3ab
    "48c1e903"                # 45C10A  shr rcx, 3
    "4881f9ffffff7f"          # 45C10E  cmp rcx, 0x7fffffff
    "0f8790020000"            # 45C115  ja 0x45c3ab
    "4889442408"              # 45C11B  mov qword ptr [rsp + 8], rax
    "4c8d1dd90e0000"          # 45C120  lea r11, [rip + 0xed9]
    "0f57c0"                  # 45C127  xorps xmm0, xmm0
    "b800400000"              # 45C12A  mov eax, 0x4000
    "83e810"                  # 45C12F  sub eax, 0x10
    "410f29840320001000"      # 45C132  movaps xmmword ptr [r11 + rax + 0x100020], xmm0
    "75f2"                    # 45C13B  jne 0x45c12f
    "4531d2"                  # 45C13D  xor r10d, r10d
    "488b0a"                  # 45C140  mov rcx, qword ptr [rdx]
    "4885c9"                  # 45C143  test rcx, rcx
    "0f8416020000"            # 45C146  je 0x45c362
    "488b4128"                # 45C14C  mov rax, qword ptr [rcx + 0x28]
    "4885c0"                  # 45C150  test rax, rax
    "0f8409020000"            # 45C153  je 0x45c362
    "4c8b4158"                # 45C159  mov r8, qword ptr [rcx + 0x58]
    "4c3b4160"                # 45C15D  cmp r8, qword ptr [rcx + 0x60]
    "0f85fb010000"            # 45C161  jne 0x45c362
    "4c8b4170"                # 45C167  mov r8, qword ptr [rcx + 0x70]
    "4c3b4178"                # 45C16B  cmp r8, qword ptr [rcx + 0x78]
    "0f85ed010000"            # 45C16F  jne 0x45c362
    "4c8b4120"                # 45C175  mov r8, qword ptr [rcx + 0x20]
    "4d01c0"                  # 45C179  add r8, r8
    "4c0b4108"                # 45C17C  or r8, qword ptr [rcx + 8]
    "4c0b81e8000000"          # 45C180  or r8, qword ptr [rcx + 0xe8]
    "4c0b8198000000"          # 45C187  or r8, qword ptr [rcx + 0x98]
    "4c0b81b0000000"          # 45C18E  or r8, qword ptr [rcx + 0xb0]
    "4c0b81c0000000"          # 45C195  or r8, qword ptr [rcx + 0xc0]
    "0f85c0010000"            # 45C19C  jne 0x45c362
    "48c1e804"                # 45C1A2  shr rax, 4
    "48c1c00d"                # 45C1A6  rol rax, 0xd
    "48334118"                # 45C1AA  xor rax, qword ptr [rcx + 0x18]
    "48338110010000"          # 45C1AE  xor rax, qword ptr [rcx + 0x110]
    "4869c095e9d15b"          # 45C1B5  imul rax, rax, 0x5bd1e995
    "4989c0"                  # 45C1BC  mov r8, rax
    "49c1e820"                # 45C1BF  shr r8, 0x20
    "4431c0"                  # 45C1C3  xor eax, r8d
    "25ff0f0000"              # 45C1C6  and eax, 0xfff
    "89442418"                # 45C1CB  mov dword ptr [rsp + 0x18], eax
    "458b8c8320001000"        # 45C1CF  mov r9d, dword ptr [r11 + rax*4 + 0x100020]
    "4585c9"                  # 45C1D7  test r9d, r9d
    "0f8457010000"            # 45C1DA  je 0x45c337
    "41ffc9"                  # 45C1E0  dec r9d
    "4f8b44cb20"              # 45C1E3  mov r8, qword ptr [r11 + r9*8 + 0x20]
    "488b4128"                # 45C1E8  mov rax, qword ptr [rcx + 0x28]
    "493b4028"                # 45C1EC  cmp rax, qword ptr [r8 + 0x28]
    "0f8534010000"            # 45C1F0  jne 0x45c32a
    "488b4118"                # 45C1F6  mov rax, qword ptr [rcx + 0x18]
    "493b4018"                # 45C1FA  cmp rax, qword ptr [r8 + 0x18]
    "0f8526010000"            # 45C1FE  jne 0x45c32a
    "488b8110010000"          # 45C204  mov rax, qword ptr [rcx + 0x110]
    "493b8010010000"          # 45C20B  cmp rax, qword ptr [r8 + 0x110]
    "0f8512010000"            # 45C212  jne 0x45c32a
    "488b81d8000000"          # 45C218  mov rax, qword ptr [rcx + 0xd8]
    "493b80d8000000"          # 45C21F  cmp rax, qword ptr [r8 + 0xd8]
    "0f85fe000000"            # 45C226  jne 0x45c32a
    "8a8118010000"            # 45C22C  mov al, byte ptr [rcx + 0x118]
    "413a8018010000"          # 45C232  cmp al, byte ptr [r8 + 0x118]
    "0f85eb000000"            # 45C239  jne 0x45c32a
    "4889542420"              # 45C23F  mov qword ptr [rsp + 0x20], rdx
    "488b4140"                # 45C244  mov rax, qword ptr [rcx + 0x40]
    "4883794810"              # 45C248  cmp qword ptr [rcx + 0x48], 0x10
    "4c8d6130"                # 45C24D  lea r12, [rcx + 0x30]
    "7204"                    # 45C251  jb 0x45c257
    "4d8b2424"                # 45C253  mov r12, qword ptr [r12]
    "4883f804"                # 45C257  cmp rax, 4
    "7231"                    # 45C25B  jb 0x45c28e
    "4889c2"                  # 45C25D  mov rdx, rax
    "41807c14ff30"            # 45C260  cmp byte ptr [r12 + rdx - 1], 0x30
    "7213"                    # 45C266  jb 0x45c27b
    "41807c14ff39"            # 45C268  cmp byte ptr [r12 + rdx - 1], 0x39
    "770b"                    # 45C26E  ja 0x45c27b
    "48ffca"                  # 45C270  dec rdx
    "4883fa03"                # 45C273  cmp rdx, 3
    "73e7"                    # 45C277  jae 0x45c260
    "eb13"                    # 45C279  jmp 0x45c28e
    "4839c2"                  # 45C27B  cmp rdx, rax
    "740e"                    # 45C27E  je 0x45c28e
    "6641817c14fe2023"        # 45C280  cmp word ptr [r12 + rdx - 2], 0x2320
    "7504"                    # 45C288  jne 0x45c28e
    "488d42fe"                # 45C28A  lea rax, [rdx - 2]
    "66480f6ec8"              # 45C28E  movq xmm1, rax
    "498b4040"                # 45C293  mov rax, qword ptr [r8 + 0x40]
    "4983784810"              # 45C297  cmp qword ptr [r8 + 0x48], 0x10
    "4d8d4030"                # 45C29C  lea r8, [r8 + 0x30]
    "7203"                    # 45C2A0  jb 0x45c2a5
    "4d8b00"                  # 45C2A2  mov r8, qword ptr [r8]
    "4883f804"                # 45C2A5  cmp rax, 4
    "7231"                    # 45C2A9  jb 0x45c2dc
    "4889c2"                  # 45C2AB  mov rdx, rax
    "41807c10ff30"            # 45C2AE  cmp byte ptr [r8 + rdx - 1], 0x30
    "7213"                    # 45C2B4  jb 0x45c2c9
    "41807c10ff39"            # 45C2B6  cmp byte ptr [r8 + rdx - 1], 0x39
    "770b"                    # 45C2BC  ja 0x45c2c9
    "48ffca"                  # 45C2BE  dec rdx
    "4883fa03"                # 45C2C1  cmp rdx, 3
    "73e7"                    # 45C2C5  jae 0x45c2ae
    "eb13"                    # 45C2C7  jmp 0x45c2dc
    "4839c2"                  # 45C2C9  cmp rdx, rax
    "740e"                    # 45C2CC  je 0x45c2dc
    "6641817c10fe2023"        # 45C2CE  cmp word ptr [r8 + rdx - 2], 0x2320
    "7504"                    # 45C2D6  jne 0x45c2dc
    "488d42fe"                # 45C2D8  lea rax, [rdx - 2]
    "66480f7eca"              # 45C2DC  movq rdx, xmm1
    "4839d0"                  # 45C2E1  cmp rax, rdx
    "753f"                    # 45C2E4  jne 0x45c325
    "4885c0"                  # 45C2E6  test rax, rax
    "7507"                    # 45C2E9  jne 0x45c2f2
    "488b542420"              # 45C2EB  mov rdx, qword ptr [rsp + 0x20]
    "eb17"                    # 45C2F0  jmp 0x45c309
    "48ffc8"                  # 45C2F2  dec rax
    "418a1404"                # 45C2F5  mov dl, byte ptr [r12 + rax]
    "413a1400"                # 45C2F9  cmp dl, byte ptr [r8 + rax]
    "7526"                    # 45C2FD  jne 0x45c325
    "4885c0"                  # 45C2FF  test rax, rax
    "75ee"                    # 45C302  jne 0x45c2f2
    "488b542420"              # 45C304  mov rdx, qword ptr [rsp + 0x20]
    "43ff848b20000800"        # 45C309  inc dword ptr [r11 + r9*4 + 0x80020]
    "488b4618"                # 45C311  mov rax, qword ptr [rsi + 0x18]
    "483b88a8030000"          # 45C315  cmp rcx, qword ptr [rax + 0x3a8]
    "7561"                    # 45C31C  jne 0x45c37f
    "4b894ccb20"              # 45C31E  mov qword ptr [r11 + r9*8 + 0x20], rcx
    "eb5a"                    # 45C323  jmp 0x45c37f
    "488b542420"              # 45C325  mov rdx, qword ptr [rsp + 0x20]
    "478b8c8b20000c00"        # 45C32A  mov r9d, dword ptr [r11 + r9*4 + 0xc0020]
    "e9a0feffff"              # 45C332  jmp 0x45c1d7
    "4181fa00000100"          # 45C337  cmp r10d, 0x10000
    "7366"                    # 45C33E  jae 0x45c3a6
    "8b442418"                # 45C340  mov eax, dword ptr [rsp + 0x18]
    "458b848320001000"        # 45C344  mov r8d, dword ptr [r11 + rax*4 + 0x100020]
    "4789849320000c00"        # 45C34C  mov dword ptr [r11 + r10*4 + 0xc0020], r8d
    "458d4201"                # 45C354  lea r8d, [r10 + 1]
    "4589848320001000"        # 45C358  mov dword ptr [r11 + rax*4 + 0x100020], r8d
    "eb09"                    # 45C360  jmp 0x45c36b
    "4181fa00000100"          # 45C362  cmp r10d, 0x10000
    "733b"                    # 45C369  jae 0x45c3a6
    "4b894cd320"              # 45C36B  mov qword ptr [r11 + r10*8 + 0x20], rcx
    "43c784932000080001000000"  # 45C370  mov dword ptr [r11 + r10*4 + 0x80020], 1
    "41ffc2"                  # 45C37C  inc r10d
    "4883c208"                # 45C37F  add rdx, 8
    "483b542410"              # 45C383  cmp rdx, qword ptr [rsp + 0x10]
    "0f82b2fdffff"            # 45C388  jb 0x45c140
    "498d4320"                # 45C38E  lea rax, [r11 + 0x20]
    "498903"                  # 45C392  mov qword ptr [r11], rax
    "4a8d04d0"                # 45C395  lea rax, [rax + r10*8]
    "49894308"                # 45C399  mov qword ptr [r11 + 8], rax
    "49894310"                # 45C39D  mov qword ptr [r11 + 0x10], rax
    "4d89dc"                  # 45C3A1  mov r12, r11
    "eb05"                    # 45C3A4  jmp 0x45c3ab
    "4c8b642408"              # 45C3A6  mov r12, qword ptr [rsp + 8]
    "4c89e0"                  # 45C3AB  mov rax, r12
    "48894500"                # 45C3AE  mov qword ptr [rbp], rax
    "c3"                      # 45C3B2  ret
)


# Show quantity for stacks or amber wear for singles. Reverse-order glyph
# IDs at rsp+0x58, length at +0x40 and current index at +0x64. Round to
# hundredths of a percent, keeping both endpoints distinct. Clipping via
# Camera::renderCroppedBox. The two increments also run on the no-badge path.

DRAW_COUNT = bytes.fromhex(
    "4883ec68"                # 45C3E0  sub rsp, 0x68
    "4c8d1d150c0000"          # 45C3E4  lea r11, [rip + 0xc15]
    "4c395d00"                # 45C3EB  cmp qword ptr [rbp], r11
    "0f8530020000"            # 45C3EF  jne 0x45c625
    "438b84bb20000800"        # 45C3F5  mov eax, dword ptr [r11 + r15*4 + 0x80020]
    "b902000000"              # 45C3FD  mov ecx, 2
    "4531c9"                  # 45C402  xor r9d, r9d
    "41b80a000000"            # 45C405  mov r8d, 0xa
    "83f802"                  # 45C40B  cmp eax, 2
    "7212"                    # 45C40E  jb 0x45c422
    "3d80969800"              # 45C410  cmp eax, 0x989680
    "0f82b2000000"            # 45C415  jb 0x45c4cd
    "ffc9"                    # 45C41B  dec ecx
    "e9ab000000"              # 45C41D  jmp 0x45c4cd
    "4b8b44fb20"              # 45C422  mov rax, qword ptr [r11 + r15*8 + 0x20]
    "4885c0"                  # 45C427  test rax, rax
    "0f84f5010000"            # 45C42A  je 0x45c625
    "4883782800"              # 45C430  cmp qword ptr [rax + 0x28], 0
    "0f84ea010000"            # 45C435  je 0x45c625
    "f20f104020"              # 45C43B  movsd xmm0, qword ptr [rax + 0x20]
    "660f57c9"                # 45C440  xorpd xmm1, xmm1
    "660f2ec1"                # 45C444  ucomisd xmm0, xmm1
    "0f86d7010000"            # 45C448  jbe 0x45c625
    "c64424580a"              # 45C44E  mov byte ptr [rsp + 0x58], 0xa
    "41b901000000"            # 45C453  mov r9d, 1
    "b801000000"              # 45C459  mov eax, 1
    "f20f2ac8"                # 45C45E  cvtsi2sd xmm1, eax
    "660f2ec1"                # 45C462  ucomisd xmm0, xmm1
    "7207"                    # 45C466  jb 0x45c46f
    "b864000000"              # 45C468  mov eax, 0x64
    "eb5e"                    # 45C46D  jmp 0x45c4cd
    "b810270000"              # 45C46F  mov eax, 0x2710
    "f20f2ac8"                # 45C474  cvtsi2sd xmm1, eax
    "f20f59c1"                # 45C478  mulsd xmm0, xmm1
    "b801000000"              # 45C47C  mov eax, 1
    "f20f2ac8"                # 45C481  cvtsi2sd xmm1, eax
    "660f2ec1"                # 45C485  ucomisd xmm0, xmm1
    "7317"                    # 45C489  jae 0x45c4a2
    "48b80a01000b000c0000"    # 45C48B  movabs rax, 0xc000b00010a
    "4889442458"              # 45C495  mov qword ptr [rsp + 0x58], rax
    "41b906000000"            # 45C49A  mov r9d, 6
    "eb3c"                    # 45C4A0  jmp 0x45c4de
    "f20f2dc0"                # 45C4A2  cvtsd2si eax, xmm0
    "ba0f270000"              # 45C4A6  mov edx, 0x270f
    "39d0"                    # 45C4AB  cmp eax, edx
    "0f47c2"                  # 45C4AD  cmova eax, edx
    "31d2"                    # 45C4B0  xor edx, edx
    "41f7f0"                  # 45C4B2  div r8d
    "88542459"                # 45C4B5  mov byte ptr [rsp + 0x59], dl
    "31d2"                    # 45C4B9  xor edx, edx
    "41f7f0"                  # 45C4BB  div r8d
    "8854245a"                # 45C4BE  mov byte ptr [rsp + 0x5a], dl
    "c644245b0b"              # 45C4C2  mov byte ptr [rsp + 0x5b], 0xb
    "41b904000000"            # 45C4C7  mov r9d, 4
    "31d2"                    # 45C4CD  xor edx, edx
    "41f7f0"                  # 45C4CF  div r8d
    "4288540c58"              # 45C4D2  mov byte ptr [rsp + r9 + 0x58], dl
    "41ffc1"                  # 45C4D7  inc r9d
    "85c0"                    # 45C4DA  test eax, eax
    "75ef"                    # 45C4DC  jne 0x45c4cd
    "44894c2440"              # 45C4DE  mov dword ptr [rsp + 0x40], r9d
    "c744246400000000"        # 45C4E3  mov dword ptr [rsp + 0x64], 0
    "894c2444"                # 45C4EB  mov dword ptr [rsp + 0x44], ecx
    "440fafc9"                # 45C4EF  imul r9d, ecx
    "41c1e102"                # 45C4F3  shl r9d, 2
    "4129c9"                  # 45C4F7  sub r9d, ecx
    "4183c108"                # 45C4FA  add r9d, 8
    "8b45b0"                  # 45C4FE  mov eax, dword ptr [rbp - 0x50]
    "0345b8"                  # 45C501  add eax, dword ptr [rbp - 0x48]
    "83e803"                  # 45C504  sub eax, 3
    "89c2"                    # 45C507  mov edx, eax
    "4429c8"                  # 45C509  sub eax, r9d
    "89442430"                # 45C50C  mov dword ptr [rsp + 0x30], eax
    "44894c2438"              # 45C510  mov dword ptr [rsp + 0x38], r9d
    "8d444904"                # 45C515  lea eax, [rcx + rcx*2 + 4]
    "29c2"                    # 45C519  sub edx, eax
    "89542448"                # 45C51B  mov dword ptr [rsp + 0x48], edx
    "8b45b4"                  # 45C51F  mov eax, dword ptr [rbp - 0x4c]
    "0345bc"                  # 45C522  add eax, dword ptr [rbp - 0x44]
    "83e813"                  # 45C525  sub eax, 0x13
    "89442434"                # 45C528  mov dword ptr [rsp + 0x34], eax
    "83c003"                  # 45C52C  add eax, 3
    "8944244c"                # 45C52F  mov dword ptr [rsp + 0x4c], eax
    "c744243c10000000"        # 45C533  mov dword ptr [rsp + 0x3c], 0x10
    "488b4e08"                # 45C53B  mov rcx, qword ptr [rsi + 8]
    "488d542430"              # 45C53F  lea rdx, [rsp + 0x30]
    "41b80c000000"            # 45C544  mov r8d, 0xc
    "41b918000000"            # 45C54A  mov r9d, 0x18
    "c744242024000000"        # 45C550  mov dword ptr [rsp + 0x20], 0x24
    "c7442428ff000000"        # 45C558  mov dword ptr [rsp + 0x28], 0xff
    "e8ab5de3ff"              # 45C560  call 0x292310
    "8b442464"                # 45C565  mov eax, dword ptr [rsp + 0x64]
    "0fb6540458"              # 45C569  movzx edx, byte ptr [rsp + rax + 0x58]
    "ff442464"                # 45C56E  inc dword ptr [rsp + 0x64]
    "c1e205"                  # 45C572  shl edx, 5
    "488d05b4000000"          # 45C575  lea rax, [rip + 0xb4]
    "4801d0"                  # 45C57C  add rax, rdx
    "4889442450"              # 45C57F  mov qword ptr [rsp + 0x50], rax
    "488b442450"              # 45C584  mov rax, qword ptr [rsp + 0x50]
    "0fb64802"                # 45C589  movzx ecx, byte ptr [rax + 2]
    "85c9"                    # 45C58D  test ecx, ecx
    "747b"                    # 45C58F  je 0x45c60c
    "0faf4c2444"              # 45C591  imul ecx, dword ptr [rsp + 0x44]
    "894c2438"                # 45C596  mov dword ptr [rsp + 0x38], ecx
    "0fb608"                  # 45C59A  movzx ecx, byte ptr [rax]
    "0faf4c2444"              # 45C59D  imul ecx, dword ptr [rsp + 0x44]
    "034c2448"                # 45C5A2  add ecx, dword ptr [rsp + 0x48]
    "894c2430"                # 45C5A6  mov dword ptr [rsp + 0x30], ecx
    "0fb64801"                # 45C5AA  movzx ecx, byte ptr [rax + 1]
    "01c9"                    # 45C5AE  add ecx, ecx
    "034c244c"                # 45C5B0  add ecx, dword ptr [rsp + 0x4c]
    "894c2434"                # 45C5B4  mov dword ptr [rsp + 0x34], ecx
    "0fb64803"                # 45C5B8  movzx ecx, byte ptr [rax + 3]
    "01c9"                    # 45C5BC  add ecx, ecx
    "894c243c"                # 45C5BE  mov dword ptr [rsp + 0x3c], ecx
    "488344245004"            # 45C5C2  add qword ptr [rsp + 0x50], 4
    "488b4e08"                # 45C5C8  mov rcx, qword ptr [rsi + 8]
    "488d542430"              # 45C5CC  lea rdx, [rsp + 0x30]
    "41b8ff000000"            # 45C5D1  mov r8d, 0xff
    "41b9f8000000"            # 45C5D7  mov r9d, 0xf8
    "c7442420cf000000"        # 45C5DD  mov dword ptr [rsp + 0x20], 0xcf
    "807c24580a"              # 45C5E5  cmp byte ptr [rsp + 0x58], 0xa
    "750e"                    # 45C5EA  jne 0x45c5fa
    "41b9c0000000"            # 45C5EC  mov r9d, 0xc0
    "c74424205d000000"        # 45C5F2  mov dword ptr [rsp + 0x20], 0x5d
    "c7442428ff000000"        # 45C5FA  mov dword ptr [rsp + 0x28], 0xff
    "e8095de3ff"              # 45C602  call 0x292310
    "e978ffffff"              # 45C607  jmp 0x45c584
    "8b442444"                # 45C60C  mov eax, dword ptr [rsp + 0x44]
    "c1e002"                  # 45C610  shl eax, 2
    "29442448"                # 45C613  sub dword ptr [rsp + 0x48], eax
    "8b442464"                # 45C617  mov eax, dword ptr [rsp + 0x64]
    "3b442440"                # 45C61B  cmp eax, dword ptr [rsp + 0x40]
    "0f8240ffffff"            # 45C61F  jb 0x45c565
    "41ffc5"                  # 45C625  inc r13d
    "49ffc7"                  # 45C628  inc r15
    "4883c468"                # 45C62B  add rsp, 0x68
    "c3"                      # 45C62F  ret
)


# Each glyph contains up to seven (x, y, width, height) strokes and a terminator.
NUMBER_STROKES = bytes.fromhex(
    "0000010501000201020101040104010100000000000000000000000000000000"  # 0
    "0100010500010101000401010204010100000000000000000000000000000000"  # 1
    "0000030102010102000201030102010101040201000000000000000000000000"  # 2
    "0000030102010104000202010004020100000000000000000000000000000000"  # 3
    "0000010302000105010201010000000000000000000000000000000000000000"  # 4
    "0000030100010102010202010203010200040201000000000000000000000000"  # 5
    "0000010501000201010202010203010201040101000000000000000000000000"  # 6
    "0000030102010102010301020000000000000000000000000000000000000000"  # 7
    "0000010501000201020101040102010101040101000000000000000000000000"  # 8
    "0000030100010102020101040102010100040201000000000000000000000000"  # 9
    "0000010102000102010201010003010202040101000000000000000000000000"  # %
    "0104010100000000000000000000000000000000000000000000000000000000"  # .
    "0200010101010101000201010103010102040101000000000000000000000000"  # <
)

# Only FacilityUI::draw and World::onMouseActionFacilityUI call these helpers.
# The native AC label, button renderer, hover reset and click sound are reused.
POWER_CALLS = {0x1D1022: 0x45C800, 0x2C79F: 0x45C900, 0x2DCCF: 0x45C920}
POWER_UNWIND = 0x45CB20

# Rows 2 and 3 only. Leave the original target and overclock rectangles
# intact. Hover IDs 6 and 7 are cleared by the native per-frame reset.
DRAW_POWER = bytes.fromhex(
    "4883ec68"                # 45C800  sub rsp, 0x68
    "48894c2440"              # 45C804  mov qword ptr [rsp + 0x40], rcx
    "4889542448"              # 45C809  mov qword ptr [rsp + 0x48], rdx
    "4c89442450"              # 45C80E  mov qword ptr [rsp + 0x50], r8
    "4c894c2458"              # 45C813  mov qword ptr [rsp + 0x58], r9
    "c744243800000000"        # 45C818  mov dword ptr [rsp + 0x38], 0
    "8d46fe"                  # 45C820  lea eax, [rsi - 2]
    "83f801"                  # 45C823  cmp eax, 1
    "0f87a1000000"            # 45C826  ja 0x45c8cd
    "4d8b8790010000"          # 45C82C  mov r8, qword ptr [r15 + 0x190]
    "4d85c0"                  # 45C833  test r8, r8
    "0f8491000000"            # 45C836  je 0x45c8cd
    "0f1002"                  # 45C83C  movups xmm0, xmmword ptr [rdx]
    "0f11442420"              # 45C83F  movups xmmword ptr [rsp + 0x20], xmm0
    "458b5730"                # 45C844  mov r10d, dword ptr [r15 + 0x30]
    "418b404c"                # 45C848  mov eax, dword ptr [r8 + 0x4c]
    "428d0450"                # 45C84C  lea eax, [rax + r10*2]
    "89442428"                # 45C850  mov dword ptr [rsp + 0x28], eax
    "4401d0"                  # 45C854  add eax, r10d
    "29442420"                # 45C857  sub dword ptr [rsp + 0x20], eax
    "8b4588"                  # 45C85B  mov eax, dword ptr [rbp - 0x78]
    "034590"                  # 45C85E  add eax, dword ptr [rbp - 0x70]
    "428d0450"                # 45C861  lea eax, [rax + r10*2]
    "4d8b9fb0010000"          # 45C865  mov r11, qword ptr [r15 + 0x1b0]
    "4103434c"                # 45C86C  add eax, dword ptr [r11 + 0x4c]
    "2b442420"                # 45C870  sub eax, dword ptr [rsp + 0x20]
    "7e2e"                    # 45C874  jle 0x45c8a4
    "4d8b5f18"                # 45C876  mov r11, qword ptr [r15 + 0x18]
    "418b5330"                # 45C87A  mov edx, dword ptr [r11 + 0x30]
    "458b5f2c"                # 45C87E  mov r11d, dword ptr [r15 + 0x2c]
    "41c1e302"                # 45C882  shl r11d, 2
    "4429da"                  # 45C886  sub edx, r11d
    "458b9fb0020000"          # 45C889  mov r11d, dword ptr [r15 + 0x2b0]
    "4401d8"                  # 45C890  add eax, r11d
    "39d0"                    # 45C893  cmp eax, edx
    "0f4fc2"                  # 45C895  cmovg eax, edx
    "4439d8"                  # 45C898  cmp eax, r11d
    "7e07"                    # 45C89B  jle 0x45c8a4
    "418987b0020000"          # 45C89D  mov dword ptr [r15 + 0x2b0], eax
    "c644243000"              # 45C8A4  mov byte ptr [rsp + 0x30], 0
    "4c8d4c2430"              # 45C8A9  lea r9, [rsp + 0x30]
    "488d542420"              # 45C8AE  lea rdx, [rsp + 0x20]
    "e8f8c3c0ff"              # 45C8B3  call 0x68cb0
    "89442438"                # 45C8B8  mov dword ptr [rsp + 0x38], eax
    "807c243000"              # 45C8BC  cmp byte ptr [rsp + 0x30], 0
    "740a"                    # 45C8C1  je 0x45c8cd
    "8d4604"                  # 45C8C3  lea eax, [rsi + 4]
    "418987c0020000"          # 45C8C6  mov dword ptr [r15 + 0x2c0], eax
    "488b4c2440"              # 45C8CD  mov rcx, qword ptr [rsp + 0x40]
    "488b542448"              # 45C8D2  mov rdx, qword ptr [rsp + 0x48]
    "4c8b442450"              # 45C8D7  mov r8, qword ptr [rsp + 0x50]
    "4c8b4c2458"              # 45C8DC  mov r9, qword ptr [rsp + 0x58]
    "e8cac3c0ff"              # 45C8E1  call 0x68cb0
    "03442438"                # 45C8E6  add eax, dword ptr [rsp + 0x38]
    "4883c468"                # 45C8EA  add rsp, 0x68
    "c3"                      # 45C8EE  ret
)

# Share the localized power tooltip and left-click path with row 5.
ROUTE_POWER = bytes.fromhex(
    "8d42fa"                  # 45C900  lea eax, [rdx - 6]
    "83f801"                  # 45C903  cmp eax, 1
    "0f87e4a9d7ff"            # 45C906  ja 0x1d72f0
    "b801000000"              # 45C90C  mov eax, 1
    "c3"                      # 45C911  ret
)

# Only intercept AC start task 21 for hover IDs 6 (FPGA) and 7 (ASIC).
SELECT_POWER = bytes.fromhex(
    "83fa15"                  # 45C920  cmp edx, 0x15
    "0f8587d5d7ff"            # 45C923  jne 0x1d9eb0
    "8b81c0020000"            # 45C929  mov eax, dword ptr [rcx + 0x2c0]
    "83e806"                  # 45C92F  sub eax, 6
    "83f801"                  # 45C932  cmp eax, 1
    "0f8775d5d7ff"            # 45C935  ja 0x1d9eb0
    "ba16000000"              # 45C93B  mov edx, 0x16
    "29c2"                    # 45C940  sub edx, eax
    "eb0c"                    # 45C942  jmp 0x45c950
)

# Iterate the validated facility. Recompute each changed root once, then
# wake waiting workers and refresh the summary once per click.
START_GROUP = bytes.fromhex(
    "4883ec68"                # 45C950  sub rsp, 0x68
    "48894c2420"              # 45C954  mov qword ptr [rsp + 0x20], rcx
    "89542428"                # 45C959  mov dword ptr [rsp + 0x28], edx
    "488b81b8010000"          # 45C95D  mov rax, qword ptr [rcx + 0x1b8]
    "4885c0"                  # 45C964  test rax, rax
    "0f8487000000"            # 45C967  je 0x45c9f4
    "4889442430"              # 45C96D  mov qword ptr [rsp + 0x30], rax
    "488b9048010000"          # 45C972  mov rdx, qword ptr [rax + 0x148]
    "4889542438"              # 45C979  mov qword ptr [rsp + 0x38], rdx
    "488b9050010000"          # 45C97E  mov rdx, qword ptr [rax + 0x150]
    "4889542440"              # 45C985  mov qword ptr [rsp + 0x40], rdx
    "c644244800"              # 45C98A  mov byte ptr [rsp + 0x48], 0
    "488b442438"              # 45C98F  mov rax, qword ptr [rsp + 0x38]
    "483b442440"              # 45C994  cmp rax, qword ptr [rsp + 0x40]
    "7337"                    # 45C999  jae 0x45c9d2
    "488b08"                  # 45C99B  mov rcx, qword ptr [rax]
    "48894c2450"              # 45C99E  mov qword ptr [rsp + 0x50], rcx
    "488344243808"            # 45C9A3  add qword ptr [rsp + 0x38], 8
    "8b542428"                # 45C9A9  mov edx, dword ptr [rsp + 0x28]
    "e88e000000"              # 45C9AD  call 0x45ca40
    "84c0"                    # 45C9B2  test al, al
    "74d9"                    # 45C9B4  je 0x45c98f
    "c644244801"              # 45C9B6  mov byte ptr [rsp + 0x48], 1
    "488b4c2430"              # 45C9BB  mov rcx, qword ptr [rsp + 0x30]
    "488b542450"              # 45C9C0  mov rdx, qword ptr [rsp + 0x50]
    "41b801000000"            # 45C9C5  mov r8d, 1
    "e8e05ad8ff"              # 45C9CB  call 0x1e24b0
    "ebbd"                    # 45C9D0  jmp 0x45c98f
    "807c244800"              # 45C9D2  cmp byte ptr [rsp + 0x48], 0
    "741b"                    # 45C9D7  je 0x45c9f4
    "488b4c2430"              # 45C9D9  mov rcx, qword ptr [rsp + 0x30]
    "4881c120010000"          # 45C9DE  add rcx, 0x120
    "e8d693d3ff"              # 45C9E5  call 0x195dc0
    "488b4c2420"              # 45C9EA  mov rcx, qword ptr [rsp + 0x20]
    "e8ec2dd7ff"              # 45C9EF  call 0x1cf7e0
    "4883c468"                # 45C9F4  add rsp, 0x68
    "c3"                      # 45C9F8  ret
)

# Walk contents. Skip running and fully worn devices. Call Item::powerUp
# only on matching miners, never on the entire rack. Return a change flag.
START_UNIT = bytes.fromhex(
    "4883ec68"                # 45CA40  sub rsp, 0x68
    "4885c9"                  # 45CA44  test rcx, rcx
    "0f849c000000"            # 45CA47  je 0x45cae9
    "488b4128"                # 45CA4D  mov rax, qword ptr [rcx + 0x28]
    "4885c0"                  # 45CA51  test rax, rax
    "0f848f000000"            # 45CA54  je 0x45cae9
    "399034020000"            # 45CA5A  cmp dword ptr [rax + 0x234], edx
    "7541"                    # 45CA60  jne 0x45caa3
    "48894c2420"              # 45CA62  mov qword ptr [rsp + 0x20], rcx
    "e87425d4ff"              # 45CA67  call 0x19efe0
    "660f57c9"                # 45CA6C  xorpd xmm1, xmm1
    "660f2ec1"                # 45CA70  ucomisd xmm0, xmm1
    "7a73"                    # 45CA74  jp 0x45cae9
    "7571"                    # 45CA76  jne 0x45cae9
    "488b4c2420"              # 45CA78  mov rcx, qword ptr [rsp + 0x20]
    "f20f104920"              # 45CA7D  movsd xmm1, qword ptr [rcx + 0x20]
    "b801000000"              # 45CA82  mov eax, 1
    "f20f2ac0"                # 45CA87  cvtsi2sd xmm0, eax
    "660f2ec1"                # 45CA8B  ucomisd xmm0, xmm1
    "7658"                    # 45CA8F  jbe 0x45cae9
    "ba01000000"              # 45CA91  mov edx, 1
    "41b801000000"            # 45CA96  mov r8d, 1
    "e86f47d4ff"              # 45CA9C  call 0x1a1210
    "eb48"                    # 45CAA1  jmp 0x45caeb
    "89542428"                # 45CAA3  mov dword ptr [rsp + 0x28], edx
    "488b4158"                # 45CAA7  mov rax, qword ptr [rcx + 0x58]
    "4889442430"              # 45CAAB  mov qword ptr [rsp + 0x30], rax
    "488b4160"                # 45CAB0  mov rax, qword ptr [rcx + 0x60]
    "4889442438"              # 45CAB4  mov qword ptr [rsp + 0x38], rax
    "c644244000"              # 45CAB9  mov byte ptr [rsp + 0x40], 0
    "488b442430"              # 45CABE  mov rax, qword ptr [rsp + 0x30]
    "483b442438"              # 45CAC3  cmp rax, qword ptr [rsp + 0x38]
    "7318"                    # 45CAC8  jae 0x45cae2
    "488b08"                  # 45CACA  mov rcx, qword ptr [rax]
    "488344243008"            # 45CACD  add qword ptr [rsp + 0x30], 8
    "8b542428"                # 45CAD3  mov edx, dword ptr [rsp + 0x28]
    "e864ffffff"              # 45CAD7  call 0x45ca40
    "08442440"                # 45CADC  or byte ptr [rsp + 0x40], al
    "ebdc"                    # 45CAE0  jmp 0x45cabe
    "0fb6442440"              # 45CAE2  movzx eax, byte ptr [rsp + 0x40]
    "eb02"                    # 45CAE7  jmp 0x45caeb
    "31c0"                    # 45CAE9  xor eax, eax
    "4883c468"                # 45CAEB  add rsp, 0x68
    "c3"                      # 45CAEF  ret
)

POWER_CODE = (
    (0x45C800, DRAW_POWER, True),
    (0x45C900, ROUTE_POWER, False),
    (0x45C920, SELECT_POWER, False),
    (0x45C950, START_GROUP, True),
    (0x45CA40, START_UNIT, True),
    (POWER_UNWIND, bytes.fromhex("0104010004c20000"), False),
)
