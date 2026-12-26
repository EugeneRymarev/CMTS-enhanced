"""Build-specific UI edits for Crypto Miner Tycoon Simulator 5.3.1 (Windows x64).

The input and the expected output are both pinned. Offsets in the code listings
are RVAs. Only new UI routines, constants and instructions are included here.
"""
import hashlib
import struct

ORIGINAL = "original"
TEXT = "text"
GARAGE = "garage"
ALL = "all"
LEGACY = "v4"
MODES = (TEXT, GARAGE, ALL)

SHA256 = {
    ORIGINAL: "f0433ec164f4e89c424810ebf31e2a9746acce255fdc1ea42d1ee983f2be21e7",
    TEXT: "f54ac68e183022e913b23a16e27c854078a557f4e889a3f694610ad87fcca896",
    GARAGE: "f648f31a5210e6ae2e1a1b71048718781ae2fb0252850bf347fd00b9c31071b3",
    ALL: "ee349aeaa3e7d9e85e971d24a6bfd1562d37653e8aeb5e41691efedf6b46eb3c",
    LEGACY: "9ea7e02cb2b52f10935488646be8e6dac3d84d1f732936c695f72f849823fe81",
}
# PE checksum of each deterministic result. A changed byte fails SHA-256 verification.
CHECKSUM = {TEXT: 0x42834E, GARAGE: 0x4255C3, ALL: 0x42C610}
ORIGINAL_SIZE = 0x421200
LAYOUT = 0x45C000
GRID = 0x45D000
VIEW = 0x45C0D0
BADGE = 0x45C3E0
DIGITS = 0x45C560
UNWIND = 0x45C6A0


def identify(data):
    digest = hashlib.sha256(data).hexdigest()
    return next((name for name, known in SHA256.items() if known == digest), None)


def combine(*states):
    """Union of features. v4 has text and the older garage comparison."""
    if not states or any(s not in SHA256 for s in states):
        raise ValueError("Unknown state")
    garage = GARAGE in states or ALL in states
    text = TEXT in states or ALL in states or LEGACY in states
    if garage:
        return ALL if text else GARAGE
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


def build(data, request):
    """Return the original bytes unchanged on a no-op. No file I/O."""
    current = identify(data)
    if current is None or request not in MODES:
        raise ValueError("Unsupported game build or patch selection")
    target = combine(current, request)
    if target == current:
        return data

    text = target in (TEXT, ALL)
    garage = target in (GARAGE, ALL)
    # Keep the same code RVAs for every combination. Garage-only leaves the
    # text area zeroed. Rebuild the extension rather than appending it twice.
    raw_size = 2048 if garage else 512
    buf = bytearray(data[:ORIGINAL_SIZE])
    buf.extend(bytes(raw_size))
    struct.pack_into("<H", buf, 0x13E, 9 if garage else 8)  # NumberOfSections
    struct.pack_into("<I", buf, 0x154, 0x33C400 + raw_size)  # SizeOfCode
    struct.pack_into("<I", buf, 0x188, 0x562000 if garage else GRID)  # SizeOfImage
    struct.pack_into("<I", buf, 0x190, CHECKSUM[target])
    _section(buf, 0x358, b".layout", 1704 if garage else 196, LAYOUT,
             raw_size, ORIGINAL_SIZE, 0x60000020)  # read + execute

    def put(rva, code):
        start = ORIGINAL_SIZE + rva - LAYOUT
        buf[start:start + len(code)] = code

    if text:
        for site, new_bytes in TEXT_EDITS.items():
            _write_code(buf, site, new_bytes)
        for site, destination in TEXT_CALLS.items():
            _call(buf, site, destination)
        put(LAYOUT, TEXT_ROUTINES)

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

    if identify(buf) != target:
        raise ValueError("Output verification failed")
    return bytes(buf)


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

GROUP_ITEMS = bytes.fromhex(
    "4989c4"                  # 45C0D0  mov r12, rax
    "488b4d10"                # 45C0D3  mov rcx, qword ptr [rbp + 0x10]
    "4881c1f8070000"          # 45C0D7  add rcx, 0x7f8
    "483b4e18"                # 45C0DE  cmp rcx, qword ptr [rsi + 0x18]
    "0f85e1020000"            # 45C0E2  jne 0x45c3c9
    "488b10"                  # 45C0E8  mov rdx, qword ptr [rax]
    "488b4808"                # 45C0EB  mov rcx, qword ptr [rax + 8]
    "48894c2410"              # 45C0EF  mov qword ptr [rsp + 0x10], rcx
    "4829d1"                  # 45C0F4  sub rcx, rdx
    "4883f910"                # 45C0F7  cmp rcx, 0x10
    "0f82c8020000"            # 45C0FB  jb 0x45c3c9
    "f6c107"                  # 45C101  test cl, 7
    "0f85bf020000"            # 45C104  jne 0x45c3c9
    "48c1e903"                # 45C10A  shr rcx, 3
    "4881f9ffffff7f"          # 45C10E  cmp rcx, 0x7fffffff
    "0f87ae020000"            # 45C115  ja 0x45c3c9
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
    "0f8434020000"            # 45C146  je 0x45c380
    "488b4128"                # 45C14C  mov rax, qword ptr [rcx + 0x28]
    "4885c0"                  # 45C150  test rax, rax
    "0f8427020000"            # 45C153  je 0x45c380
    "4c8b4158"                # 45C159  mov r8, qword ptr [rcx + 0x58]
    "4c3b4160"                # 45C15D  cmp r8, qword ptr [rcx + 0x60]
    "0f8519020000"            # 45C161  jne 0x45c380
    "4c8b4170"                # 45C167  mov r8, qword ptr [rcx + 0x70]
    "4c3b4178"                # 45C16B  cmp r8, qword ptr [rcx + 0x78]
    "0f850b020000"            # 45C16F  jne 0x45c380
    "4c8b4108"                # 45C175  mov r8, qword ptr [rcx + 8]
    "4c0b81e8000000"          # 45C179  or r8, qword ptr [rcx + 0xe8]
    "4c0b8198000000"          # 45C180  or r8, qword ptr [rcx + 0x98]
    "4c0b81b0000000"          # 45C187  or r8, qword ptr [rcx + 0xb0]
    "4c0b81c0000000"          # 45C18E  or r8, qword ptr [rcx + 0xc0]
    "0f85e5010000"            # 45C195  jne 0x45c380
    "48c1e804"                # 45C19B  shr rax, 4
    "48334120"                # 45C19F  xor rax, qword ptr [rcx + 0x20]
    "48c1c00d"                # 45C1A3  rol rax, 0xd
    "48334118"                # 45C1A7  xor rax, qword ptr [rcx + 0x18]
    "48338110010000"          # 45C1AB  xor rax, qword ptr [rcx + 0x110]
    "4869c095e9d15b"          # 45C1B2  imul rax, rax, 0x5bd1e995
    "4989c0"                  # 45C1B9  mov r8, rax
    "49c1e820"                # 45C1BC  shr r8, 0x20
    "4431c0"                  # 45C1C0  xor eax, r8d
    "25ff0f0000"              # 45C1C3  and eax, 0xfff
    "89442418"                # 45C1C8  mov dword ptr [rsp + 0x18], eax
    "458b8c8320001000"        # 45C1CC  mov r9d, dword ptr [r11 + rax*4 + 0x100020]
    "4585c9"                  # 45C1D4  test r9d, r9d
    "0f8478010000"            # 45C1D7  je 0x45c355
    "41ffc9"                  # 45C1DD  dec r9d
    "4f8b44cb20"              # 45C1E0  mov r8, qword ptr [r11 + r9*8 + 0x20]
    "488b4128"                # 45C1E5  mov rax, qword ptr [rcx + 0x28]
    "493b4028"                # 45C1E9  cmp rax, qword ptr [r8 + 0x28]
    "0f8555010000"            # 45C1ED  jne 0x45c348
    "488b4120"                # 45C1F3  mov rax, qword ptr [rcx + 0x20]
    "493b4020"                # 45C1F7  cmp rax, qword ptr [r8 + 0x20]
    "0f8547010000"            # 45C1FB  jne 0x45c348
    "488b4118"                # 45C201  mov rax, qword ptr [rcx + 0x18]
    "493b4018"                # 45C205  cmp rax, qword ptr [r8 + 0x18]
    "0f8539010000"            # 45C209  jne 0x45c348
    "488b8110010000"          # 45C20F  mov rax, qword ptr [rcx + 0x110]
    "493b8010010000"          # 45C216  cmp rax, qword ptr [r8 + 0x110]
    "0f8525010000"            # 45C21D  jne 0x45c348
    "488b81d8000000"          # 45C223  mov rax, qword ptr [rcx + 0xd8]
    "493b80d8000000"          # 45C22A  cmp rax, qword ptr [r8 + 0xd8]
    "0f8511010000"            # 45C231  jne 0x45c348
    "8b8128010000"            # 45C237  mov eax, dword ptr [rcx + 0x128]
    "413b8028010000"          # 45C23D  cmp eax, dword ptr [r8 + 0x128]
    "0f85fe000000"            # 45C244  jne 0x45c348
    "8a8118010000"            # 45C24A  mov al, byte ptr [rcx + 0x118]
    "413a8018010000"          # 45C250  cmp al, byte ptr [r8 + 0x118]
    "0f85eb000000"            # 45C257  jne 0x45c348
    "4889542420"              # 45C25D  mov qword ptr [rsp + 0x20], rdx
    "488b4140"                # 45C262  mov rax, qword ptr [rcx + 0x40]
    "4883794810"              # 45C266  cmp qword ptr [rcx + 0x48], 0x10
    "4c8d6130"                # 45C26B  lea r12, [rcx + 0x30]
    "7204"                    # 45C26F  jb 0x45c275
    "4d8b2424"                # 45C271  mov r12, qword ptr [r12]
    "4883f804"                # 45C275  cmp rax, 4
    "7231"                    # 45C279  jb 0x45c2ac
    "4889c2"                  # 45C27B  mov rdx, rax
    "41807c14ff30"            # 45C27E  cmp byte ptr [r12 + rdx - 1], 0x30
    "7213"                    # 45C284  jb 0x45c299
    "41807c14ff39"            # 45C286  cmp byte ptr [r12 + rdx - 1], 0x39
    "770b"                    # 45C28C  ja 0x45c299
    "48ffca"                  # 45C28E  dec rdx
    "4883fa03"                # 45C291  cmp rdx, 3
    "73e7"                    # 45C295  jae 0x45c27e
    "eb13"                    # 45C297  jmp 0x45c2ac
    "4839c2"                  # 45C299  cmp rdx, rax
    "740e"                    # 45C29C  je 0x45c2ac
    "6641817c14fe2023"        # 45C29E  cmp word ptr [r12 + rdx - 2], 0x2320
    "7504"                    # 45C2A6  jne 0x45c2ac
    "488d42fe"                # 45C2A8  lea rax, [rdx - 2]
    "66480f6ec8"              # 45C2AC  movq xmm1, rax
    "498b4040"                # 45C2B1  mov rax, qword ptr [r8 + 0x40]
    "4983784810"              # 45C2B5  cmp qword ptr [r8 + 0x48], 0x10
    "4d8d4030"                # 45C2BA  lea r8, [r8 + 0x30]
    "7203"                    # 45C2BE  jb 0x45c2c3
    "4d8b00"                  # 45C2C0  mov r8, qword ptr [r8]
    "4883f804"                # 45C2C3  cmp rax, 4
    "7231"                    # 45C2C7  jb 0x45c2fa
    "4889c2"                  # 45C2C9  mov rdx, rax
    "41807c10ff30"            # 45C2CC  cmp byte ptr [r8 + rdx - 1], 0x30
    "7213"                    # 45C2D2  jb 0x45c2e7
    "41807c10ff39"            # 45C2D4  cmp byte ptr [r8 + rdx - 1], 0x39
    "770b"                    # 45C2DA  ja 0x45c2e7
    "48ffca"                  # 45C2DC  dec rdx
    "4883fa03"                # 45C2DF  cmp rdx, 3
    "73e7"                    # 45C2E3  jae 0x45c2cc
    "eb13"                    # 45C2E5  jmp 0x45c2fa
    "4839c2"                  # 45C2E7  cmp rdx, rax
    "740e"                    # 45C2EA  je 0x45c2fa
    "6641817c10fe2023"        # 45C2EC  cmp word ptr [r8 + rdx - 2], 0x2320
    "7504"                    # 45C2F4  jne 0x45c2fa
    "488d42fe"                # 45C2F6  lea rax, [rdx - 2]
    "66480f7eca"              # 45C2FA  movq rdx, xmm1
    "4839d0"                  # 45C2FF  cmp rax, rdx
    "753f"                    # 45C302  jne 0x45c343
    "4885c0"                  # 45C304  test rax, rax
    "7507"                    # 45C307  jne 0x45c310
    "488b542420"              # 45C309  mov rdx, qword ptr [rsp + 0x20]
    "eb17"                    # 45C30E  jmp 0x45c327
    "48ffc8"                  # 45C310  dec rax
    "418a1404"                # 45C313  mov dl, byte ptr [r12 + rax]
    "413a1400"                # 45C317  cmp dl, byte ptr [r8 + rax]
    "7526"                    # 45C31B  jne 0x45c343
    "4885c0"                  # 45C31D  test rax, rax
    "75ee"                    # 45C320  jne 0x45c310
    "488b542420"              # 45C322  mov rdx, qword ptr [rsp + 0x20]
    "43ff848b20000800"        # 45C327  inc dword ptr [r11 + r9*4 + 0x80020]
    "488b4618"                # 45C32F  mov rax, qword ptr [rsi + 0x18]
    "483b88a8030000"          # 45C333  cmp rcx, qword ptr [rax + 0x3a8]
    "7561"                    # 45C33A  jne 0x45c39d
    "4b894ccb20"              # 45C33C  mov qword ptr [r11 + r9*8 + 0x20], rcx
    "eb5a"                    # 45C341  jmp 0x45c39d
    "488b542420"              # 45C343  mov rdx, qword ptr [rsp + 0x20]
    "478b8c8b20000c00"        # 45C348  mov r9d, dword ptr [r11 + r9*4 + 0xc0020]
    "e97ffeffff"              # 45C350  jmp 0x45c1d4
    "4181fa00000100"          # 45C355  cmp r10d, 0x10000
    "7366"                    # 45C35C  jae 0x45c3c4
    "8b442418"                # 45C35E  mov eax, dword ptr [rsp + 0x18]
    "458b848320001000"        # 45C362  mov r8d, dword ptr [r11 + rax*4 + 0x100020]
    "4789849320000c00"        # 45C36A  mov dword ptr [r11 + r10*4 + 0xc0020], r8d
    "458d4201"                # 45C372  lea r8d, [r10 + 1]
    "4589848320001000"        # 45C376  mov dword ptr [r11 + rax*4 + 0x100020], r8d
    "eb09"                    # 45C37E  jmp 0x45c389
    "4181fa00000100"          # 45C380  cmp r10d, 0x10000
    "733b"                    # 45C387  jae 0x45c3c4
    "4b894cd320"              # 45C389  mov qword ptr [r11 + r10*8 + 0x20], rcx
    "43c784932000080001000000"  # 45C38E  mov dword ptr [r11 + r10*4 + 0x80020], 1
    "41ffc2"                  # 45C39A  inc r10d
    "4883c208"                # 45C39D  add rdx, 8
    "483b542410"              # 45C3A1  cmp rdx, qword ptr [rsp + 0x10]
    "0f8294fdffff"            # 45C3A6  jb 0x45c140
    "498d4320"                # 45C3AC  lea rax, [r11 + 0x20]
    "498903"                  # 45C3B0  mov qword ptr [r11], rax
    "4a8d04d0"                # 45C3B3  lea rax, [rax + r10*8]
    "49894308"                # 45C3B7  mov qword ptr [r11 + 8], rax
    "49894310"                # 45C3BB  mov qword ptr [r11 + 0x10], rax
    "4d89dc"                  # 45C3BF  mov r12, r11
    "eb05"                    # 45C3C2  jmp 0x45c3c9
    "4c8b642408"              # 45C3C4  mov r12, qword ptr [rsp + 8]
    "4c89e0"                  # 45C3C9  mov rax, r12
    "48894500"                # 45C3CC  mov qword ptr [rbp], rax
    "c3"                      # 45C3D0  ret
)


# Draw a clipped quantity at the lower right of each stack. Calls the game's
# Camera::renderCroppedBox. The two increments also run on the no-badge path.

DRAW_COUNT = bytes.fromhex(
    "4883ec68"                # 45C3E0  sub rsp, 0x68
    "4c8d1d150c0000"          # 45C3E4  lea r11, [rip + 0xc15]
    "4c395d00"                # 45C3EB  cmp qword ptr [rbp], r11
    "0f8557010000"            # 45C3EF  jne 0x45c54c
    "438b84bb20000800"        # 45C3F5  mov eax, dword ptr [r11 + r15*4 + 0x80020]
    "83f802"                  # 45C3FD  cmp eax, 2
    "0f8246010000"            # 45C400  jb 0x45c54c
    "89442440"                # 45C406  mov dword ptr [rsp + 0x40], eax
    "b902000000"              # 45C40A  mov ecx, 2
    "3d80969800"              # 45C40F  cmp eax, 0x989680
    "7202"                    # 45C414  jb 0x45c418
    "ffc9"                    # 45C416  dec ecx
    "894c2444"                # 45C418  mov dword ptr [rsp + 0x44], ecx
    "41b80a000000"            # 45C41C  mov r8d, 0xa
    "4531c9"                  # 45C422  xor r9d, r9d
    "31d2"                    # 45C425  xor edx, edx
    "41f7f0"                  # 45C427  div r8d
    "4101c9"                  # 45C42A  add r9d, ecx
    "85c0"                    # 45C42D  test eax, eax
    "75f4"                    # 45C42F  jne 0x45c425
    "41c1e102"                # 45C431  shl r9d, 2
    "4129c9"                  # 45C435  sub r9d, ecx
    "4183c108"                # 45C438  add r9d, 8
    "8b45b0"                  # 45C43C  mov eax, dword ptr [rbp - 0x50]
    "0345b8"                  # 45C43F  add eax, dword ptr [rbp - 0x48]
    "83e803"                  # 45C442  sub eax, 3
    "89c2"                    # 45C445  mov edx, eax
    "4429c8"                  # 45C447  sub eax, r9d
    "89442430"                # 45C44A  mov dword ptr [rsp + 0x30], eax
    "44894c2438"              # 45C44E  mov dword ptr [rsp + 0x38], r9d
    "8d444904"                # 45C453  lea eax, [rcx + rcx*2 + 4]
    "29c2"                    # 45C457  sub edx, eax
    "89542448"                # 45C459  mov dword ptr [rsp + 0x48], edx
    "8b45b4"                  # 45C45D  mov eax, dword ptr [rbp - 0x4c]
    "0345bc"                  # 45C460  add eax, dword ptr [rbp - 0x44]
    "83e813"                  # 45C463  sub eax, 0x13
    "89442434"                # 45C466  mov dword ptr [rsp + 0x34], eax
    "83c003"                  # 45C46A  add eax, 3
    "8944244c"                # 45C46D  mov dword ptr [rsp + 0x4c], eax
    "c744243c10000000"        # 45C471  mov dword ptr [rsp + 0x3c], 0x10
    "488b4e08"                # 45C479  mov rcx, qword ptr [rsi + 8]
    "488d542430"              # 45C47D  lea rdx, [rsp + 0x30]
    "41b80c000000"            # 45C482  mov r8d, 0xc
    "41b918000000"            # 45C488  mov r9d, 0x18
    "c744242024000000"        # 45C48E  mov dword ptr [rsp + 0x20], 0x24
    "c7442428ff000000"        # 45C496  mov dword ptr [rsp + 0x28], 0xff
    "e86d5ee3ff"              # 45C49E  call 0x292310
    "8b442440"                # 45C4A3  mov eax, dword ptr [rsp + 0x40]
    "31d2"                    # 45C4A7  xor edx, edx
    "b90a000000"              # 45C4A9  mov ecx, 0xa
    "f7f1"                    # 45C4AE  div ecx
    "89442440"                # 45C4B0  mov dword ptr [rsp + 0x40], eax
    "c1e205"                  # 45C4B4  shl edx, 5
    "488d05a2000000"          # 45C4B7  lea rax, [rip + 0xa2]
    "4801d0"                  # 45C4BE  add rax, rdx
    "4889442450"              # 45C4C1  mov qword ptr [rsp + 0x50], rax
    "488b442450"              # 45C4C6  mov rax, qword ptr [rsp + 0x50]
    "0fb64802"                # 45C4CB  movzx ecx, byte ptr [rax + 2]
    "85c9"                    # 45C4CF  test ecx, ecx
    "7463"                    # 45C4D1  je 0x45c536
    "0faf4c2444"              # 45C4D3  imul ecx, dword ptr [rsp + 0x44]
    "894c2438"                # 45C4D8  mov dword ptr [rsp + 0x38], ecx
    "0fb608"                  # 45C4DC  movzx ecx, byte ptr [rax]
    "0faf4c2444"              # 45C4DF  imul ecx, dword ptr [rsp + 0x44]
    "034c2448"                # 45C4E4  add ecx, dword ptr [rsp + 0x48]
    "894c2430"                # 45C4E8  mov dword ptr [rsp + 0x30], ecx
    "0fb64801"                # 45C4EC  movzx ecx, byte ptr [rax + 1]
    "01c9"                    # 45C4F0  add ecx, ecx
    "034c244c"                # 45C4F2  add ecx, dword ptr [rsp + 0x4c]
    "894c2434"                # 45C4F6  mov dword ptr [rsp + 0x34], ecx
    "0fb64803"                # 45C4FA  movzx ecx, byte ptr [rax + 3]
    "01c9"                    # 45C4FE  add ecx, ecx
    "894c243c"                # 45C500  mov dword ptr [rsp + 0x3c], ecx
    "488344245004"            # 45C504  add qword ptr [rsp + 0x50], 4
    "488b4e08"                # 45C50A  mov rcx, qword ptr [rsi + 8]
    "488d542430"              # 45C50E  lea rdx, [rsp + 0x30]
    "41b8ff000000"            # 45C513  mov r8d, 0xff
    "41b9f8000000"            # 45C519  mov r9d, 0xf8
    "c7442420cf000000"        # 45C51F  mov dword ptr [rsp + 0x20], 0xcf
    "c7442428ff000000"        # 45C527  mov dword ptr [rsp + 0x28], 0xff
    "e8dc5de3ff"              # 45C52F  call 0x292310
    "eb90"                    # 45C534  jmp 0x45c4c6
    "8b442444"                # 45C536  mov eax, dword ptr [rsp + 0x44]
    "c1e002"                  # 45C53A  shl eax, 2
    "29442448"                # 45C53D  sub dword ptr [rsp + 0x48], eax
    "837c244000"              # 45C541  cmp dword ptr [rsp + 0x40], 0
    "0f8557ffffff"            # 45C546  jne 0x45c4a3
    "41ffc5"                  # 45C54C  inc r13d
    "49ffc7"                  # 45C54F  inc r15
    "4883c468"                # 45C552  add rsp, 0x68
    "c3"                      # 45C556  ret
)


# Each digit contains up to seven (x, y, width, height) strokes and a terminator.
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
)
