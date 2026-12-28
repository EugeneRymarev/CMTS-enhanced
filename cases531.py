"""CMTS 5.3.1 x64 bulk PC case transfers. Called only on hash-verified images.

The code listing uses offsets in .cases. Native destinations are game RVAs.
The planner writes only to its caller's stack. Each record holds relative
x, y, slot (three words), width and height (bytes, only used for drives).
"""
import struct

# Call site -> (original destination, new offset). FETCH now removes jobs
# before moving the vector, so the second job removal must be skipped.
CALLS = {
    0xc9ae: (0xe3d0, 0x210),
    0xec06: (0xd2c0, 0x280),
    0xec25: (0x1950c0, None),
    0xc9d5: (0x19e260, 0x3e0),
    0xd719: (0x19e260, 0x3e0),
    0xc9fd: (0x19bc40, 0x450),
    0xf2586: (0x19dc30, 0x480),
    0xf2422: (0x19dc30, 0x500),
    0xee21: (0xf080, 0x4c0),
}

# Check empty template, type, sockets, exclusive slots and drive rectangles.
PLAN = bytes.fromhex(
    "4883ec78"                 # 0000  sub rsp, 0x78
    "4c89442420"               # 0004  mov qword ptr [rsp + 0x20], r8
    "4c89442428"               # 0009  mov qword ptr [rsp + 0x28], r8
    "488b4158"                 # 000e  mov rax, qword ptr [rcx + 0x58]
    "4889442430"               # 0012  mov qword ptr [rsp + 0x30], rax
    "4c8b4960"                 # 0017  mov r9, qword ptr [rcx + 0x60]
    "4c894c2438"               # 001b  mov qword ptr [rsp + 0x38], r9
    "4929c1"                   # 0020  sub r9, rax
    "4981f900040000"           # 0023  cmp r9, 0x400
    "0f87b8010000"             # 002a  ja 0x1e8
    "4885d2"                   # 0030  test rdx, rdx
    "0f84af010000"             # 0033  je 0x1e8
    "488b4258"                 # 0039  mov rax, qword ptr [rdx + 0x58]
    "483b4260"                 # 003d  cmp rax, qword ptr [rdx + 0x60]
    "0f85a1010000"             # 0041  jne 0x1e8
    "488b5228"                 # 0047  mov rdx, qword ptr [rdx + 0x28]
    "4885d2"                   # 004b  test rdx, rdx
    "0f8494010000"             # 004e  je 0x1e8
    "83ba3402000004"           # 0054  cmp dword ptr [rdx + 0x234], 4
    "0f8587010000"             # 005b  jne 0x1e8
    "83ba3002000005"           # 0061  cmp dword ptr [rdx + 0x230], 5
    "0f857a010000"             # 0068  jne 0x1e8
    "488b82a0010000"           # 006e  mov rax, qword ptr [rdx + 0x1a0]
    "4889442440"               # 0075  mov qword ptr [rsp + 0x40], rax
    "488b92a8010000"           # 007a  mov rdx, qword ptr [rdx + 0x1a8]
    "4889542448"               # 0081  mov qword ptr [rsp + 0x48], rdx
    "488b442430"               # 0086  mov rax, qword ptr [rsp + 0x30]
    "483b442438"               # 008b  cmp rax, qword ptr [rsp + 0x38]
    "0f844b010000"             # 0090  je 0x1e1
    "488b00"                   # 0096  mov rax, qword ptr [rax]
    "4885c0"                   # 0099  test rax, rax
    "0f8446010000"             # 009c  je 0x1e8
    "488b4828"                 # 00a2  mov rcx, qword ptr [rax + 0x28]
    "4885c9"                   # 00a6  test rcx, rcx
    "0f8439010000"             # 00a9  je 0x1e8
    "48894c2450"               # 00af  mov qword ptr [rsp + 0x50], rcx
    "31c0"                     # 00b4  xor eax, eax
    "89442460"                 # 00b6  mov dword ptr [rsp + 0x60], eax
    "488b542440"               # 00ba  mov rdx, qword ptr [rsp + 0x40]
    "483b542448"               # 00bf  cmp rdx, qword ptr [rsp + 0x48]
    "0f831e010000"             # 00c4  jae 0x1e8
    "4889542458"               # 00ca  mov qword ptr [rsp + 0x58], rdx
    "488b4c2450"               # 00cf  mov rcx, qword ptr [rsp + 0x50]
    "e8e77d1600"               # 00d4  call 0x167ec0
    "488b542458"               # 00d9  mov rdx, qword ptr [rsp + 0x58]
    "84c0"                     # 00de  test al, al
    "0f84c1000000"             # 00e0  je 0x1a7
    "448b420c"                 # 00e6  mov r8d, dword ptr [rdx + 0xc]
    "448b4a10"                 # 00ea  mov r9d, dword ptr [rdx + 0x10]
    "833a0a"                   # 00ee  cmp dword ptr [rdx], 0xa
    "750c"                     # 00f1  jne 0xff
    "488b442450"               # 00f3  mov rax, qword ptr [rsp + 0x50]
    "448b00"                   # 00f8  mov r8d, dword ptr [rax]
    "448b4804"                 # 00fb  mov r9d, dword ptr [rax + 4]
    "4585c0"                   # 00ff  test r8d, r8d
    "0f8ee0000000"             # 0102  jle 0x1e8
    "4585c9"                   # 0108  test r9d, r9d
    "0f8ed7000000"             # 010b  jle 0x1e8
    "4181f8ff000000"           # 0111  cmp r8d, 0xff
    "0f87ca000000"             # 0118  ja 0x1e8
    "4181f900020000"           # 011e  cmp r9d, 0x200
    "0f87bd000000"             # 0125  ja 0x1e8
    "4531db"                   # 012b  xor r11d, r11d
    "438d040b"                 # 012e  lea eax, [r11 + r9]
    "3b4210"                   # 0132  cmp eax, dword ptr [rdx + 0x10]
    "7f70"                     # 0135  jg 0x1a7
    "4531d2"                   # 0137  xor r10d, r10d
    "438d0402"                 # 013a  lea eax, [r10 + r8]
    "3b420c"                   # 013e  cmp eax, dword ptr [rdx + 0xc]
    "7f5e"                     # 0141  jg 0x1a1
    "488b4c2420"               # 0143  mov rcx, qword ptr [rsp + 0x20]
    "483b4c2428"               # 0148  cmp rcx, qword ptr [rsp + 0x28]
    "7468"                     # 014d  je 0x1b7
    "0fb74104"                 # 014f  movzx eax, word ptr [rcx + 4]
    "3b442460"                 # 0153  cmp eax, dword ptr [rsp + 0x60]
    "7542"                     # 0157  jne 0x19b
    "833a0a"                   # 0159  cmp dword ptr [rdx], 0xa
    "7549"                     # 015c  jne 0x1a7
    "0fb701"                   # 015e  movzx eax, word ptr [rcx]
    "0fb65106"                 # 0161  movzx edx, byte ptr [rcx + 6]
    "01c2"                     # 0165  add edx, eax
    "4139d2"                   # 0167  cmp r10d, edx
    "7d2a"                     # 016a  jge 0x196
    "438d1402"                 # 016c  lea edx, [r10 + r8]
    "39c2"                     # 0170  cmp edx, eax
    "7e22"                     # 0172  jle 0x196
    "0fb74102"                 # 0174  movzx eax, word ptr [rcx + 2]
    "0fb65107"                 # 0178  movzx edx, byte ptr [rcx + 7]
    "01c2"                     # 017c  add edx, eax
    "4139d3"                   # 017e  cmp r11d, edx
    "7d13"                     # 0181  jge 0x196
    "438d140b"                 # 0183  lea edx, [r11 + r9]
    "39c2"                     # 0187  cmp edx, eax
    "7e0b"                     # 0189  jle 0x196
    "488b542458"               # 018b  mov rdx, qword ptr [rsp + 0x58]
    "4183c20a"                 # 0190  add r10d, 0xa
    "eba4"                     # 0194  jmp 0x13a
    "488b542458"               # 0196  mov rdx, qword ptr [rsp + 0x58]
    "4883c108"                 # 019b  add rcx, 8
    "eba7"                     # 019f  jmp 0x148
    "4183c30a"                 # 01a1  add r11d, 0xa
    "eb87"                     # 01a5  jmp 0x12e
    "4881c288000000"           # 01a7  add rdx, 0x88
    "ff442460"                 # 01ae  inc dword ptr [rsp + 0x60]
    "e908ffffff"               # 01b2  jmp 0xbf
    "66448911"                 # 01b7  mov word ptr [rcx], r10w
    "6644895902"               # 01bb  mov word ptr [rcx + 2], r11w
    "8b442460"                 # 01c0  mov eax, dword ptr [rsp + 0x60]
    "66894104"                 # 01c4  mov word ptr [rcx + 4], ax
    "44884106"                 # 01c8  mov byte ptr [rcx + 6], r8b
    "44884907"                 # 01cc  mov byte ptr [rcx + 7], r9b
    "488344242808"             # 01d0  add qword ptr [rsp + 0x28], 8
    "488344243008"             # 01d6  add qword ptr [rsp + 0x30], 8
    "e9a5feffff"               # 01dc  jmp 0x86
    "b801000000"               # 01e1  mov eax, 1
    "eb02"                     # 01e6  jmp 0x1ea
    "31c0"                     # 01e8  xor eax, eax
    "4883c478"                 # 01ea  add rsp, 0x78
    "c3"                       # 01ee  ret
)

# Count only transferable PCs in the replacement preview.
MATCH = bytes.fromhex(
    "4881ec48040000"           # 0210  sub rsp, 0x448
    "48894c2420"               # 0217  mov qword ptr [rsp + 0x20], rcx
    "4889542428"               # 021c  mov qword ptr [rsp + 0x28], rdx
    "e8aae10000"               # 0221  call 0xe3d0
    "84c0"                     # 0226  test al, al
    "7436"                     # 0228  je 0x260
    "488b4c2428"               # 022a  mov rcx, qword ptr [rsp + 0x28]
    "488b5128"                 # 022f  mov rdx, qword ptr [rcx + 0x28]
    "83ba3002000005"           # 0233  cmp dword ptr [rdx + 0x230], 5
    "7524"                     # 023a  jne 0x260
    "83ba3402000004"           # 023c  cmp dword ptr [rdx + 0x234], 4
    "751b"                     # 0243  jne 0x260
    "488b542420"               # 0245  mov rdx, qword ptr [rsp + 0x20]
    "488b92e8060000"           # 024a  mov rdx, qword ptr [rdx + 0x6e8]
    "4885d2"                   # 0251  test rdx, rdx
    "740a"                     # 0254  je 0x260
    "4c8d442440"               # 0256  lea r8, [rsp + 0x40]
    "e8a0fdffff"               # 025b  call 0
    "4881c448040000"           # 0260  add rsp, 0x448
    "c3"                       # 0267  ret
)

# Plan before acquisition. Remove jobs, relocate direct children, then swap
# the complete owning vectors and PSU efficiency. Nested items keep identity.
FETCH = bytes.fromhex(
    "4881ec48040000"           # 0280  sub rsp, 0x448
    "48894c2420"               # 0287  mov qword ptr [rsp + 0x20], rcx
    "4889542428"               # 028c  mov qword ptr [rsp + 0x28], rdx
    "4c89442430"               # 0291  mov qword ptr [rsp + 0x30], r8
    "488b4228"                 # 0296  mov rax, qword ptr [rdx + 0x28]
    "83b83002000005"           # 029a  cmp dword ptr [rax + 0x230], 5
    "7536"                     # 02a1  jne 0x2d9
    "83b83402000004"           # 02a3  cmp dword ptr [rax + 0x234], 4
    "752d"                     # 02aa  jne 0x2d9
    "488b91e8060000"           # 02ac  mov rdx, qword ptr [rcx + 0x6e8]
    "488b4c2428"               # 02b3  mov rcx, qword ptr [rsp + 0x28]
    "4c8d442440"               # 02b8  lea r8, [rsp + 0x40]
    "e83efdffff"               # 02bd  call 0
    "84c0"                     # 02c2  test al, al
    "0f84f7000000"             # 02c4  je 0x3c1
    "488b4c2420"               # 02ca  mov rcx, qword ptr [rsp + 0x20]
    "488b542428"               # 02cf  mov rdx, qword ptr [rsp + 0x28]
    "4c8b442430"               # 02d4  mov r8, qword ptr [rsp + 0x30]
    "e8e2cf0000"               # 02d9  call 0xd2c0
    "4885c0"                   # 02de  test rax, rax
    "0f84da000000"             # 02e1  je 0x3c1
    "4889442438"               # 02e7  mov qword ptr [rsp + 0x38], rax
    "488b542428"               # 02ec  mov rdx, qword ptr [rsp + 0x28]
    "498d8d20010000"           # 02f1  lea rcx, [r13 + 0x120]
    "e8c34d1900"               # 02f8  call 0x1950c0
    "488b442438"               # 02fd  mov rax, qword ptr [rsp + 0x38]
    "488b542428"               # 0302  mov rdx, qword ptr [rsp + 0x28]
    "488b4a28"                 # 0307  mov rcx, qword ptr [rdx + 0x28]
    "83b93402000004"           # 030b  cmp dword ptr [rcx + 0x234], 4
    "0f85ab000000"             # 0312  jne 0x3c3
    "4c8b4258"                 # 0318  mov r8, qword ptr [rdx + 0x58]
    "4c3b4260"                 # 031c  cmp r8, qword ptr [rdx + 0x60]
    "0f849d000000"             # 0320  je 0x3c3
    "0fb74a56"                 # 0326  movzx ecx, word ptr [rdx + 0x56]
    "66894856"                 # 032a  mov word ptr [rax + 0x56], cx
    "488b4828"                 # 032e  mov rcx, qword ptr [rax + 0x28]
    "488b89a0010000"           # 0332  mov rcx, qword ptr [rcx + 0x1a0]
    "4c8d4c2440"               # 0339  lea r9, [rsp + 0x40]
    "4d8b10"                   # 033e  mov r10, qword ptr [r8]
    "450fb75904"               # 0341  movzx r11d, word ptr [r9 + 4]
    "6645895a54"               # 0346  mov word ptr [r10 + 0x54], r11w
    "4d69db88000000"           # 034b  imul r11, r11, 0x88
    "4901cb"                   # 0352  add r11, rcx
    "410fb711"                 # 0355  movzx edx, word ptr [r9]
    "41035304"                 # 0359  add edx, dword ptr [r11 + 4]
    "6641895250"               # 035d  mov word ptr [r10 + 0x50], dx
    "410fb75102"               # 0362  movzx edx, word ptr [r9 + 2]
    "41035308"                 # 0367  add edx, dword ptr [r11 + 8]
    "6641895252"               # 036b  mov word ptr [r10 + 0x52], dx
    "488b542428"               # 0370  mov rdx, qword ptr [rsp + 0x28]
    "4983c108"                 # 0375  add r9, 8
    "4983c008"                 # 0379  add r8, 8
    "4c3b4260"                 # 037d  cmp r8, qword ptr [rdx + 0x60]
    "72bb"                     # 0381  jb 0x33e
    "0f104258"                 # 0383  movups xmm0, xmmword ptr [rdx + 0x58]
    "0f104858"                 # 0387  movups xmm1, xmmword ptr [rax + 0x58]
    "0f114a58"                 # 038b  movups xmmword ptr [rdx + 0x58], xmm1
    "0f114058"                 # 038f  movups xmmword ptr [rax + 0x58], xmm0
    "488b4868"                 # 0393  mov rcx, qword ptr [rax + 0x68]
    "4c8b4268"                 # 0397  mov r8, qword ptr [rdx + 0x68]
    "4c894068"                 # 039b  mov qword ptr [rax + 0x68], r8
    "48894a68"                 # 039f  mov qword ptr [rdx + 0x68], rcx
    "488b8ad8000000"           # 03a3  mov rcx, qword ptr [rdx + 0xd8]
    "4c8b80d8000000"           # 03aa  mov r8, qword ptr [rax + 0xd8]
    "488988d8000000"           # 03b1  mov qword ptr [rax + 0xd8], rcx
    "4c8982d8000000"           # 03b8  mov qword ptr [rdx + 0xd8], r8
    "eb02"                     # 03bf  jmp 0x3c3
    "31c0"                     # 03c1  xor eax, eax
    "4881c448040000"           # 03c3  add rsp, 0x448
    "c3"                       # 03ca  ret
)

# Evaluate a non-owning, empty view for preview and affordability checks.
PRICE = bytes.fromhex(
    "4881ec58010000"           # 03e0  sub rsp, 0x158
    "488b4128"                 # 03e7  mov rax, qword ptr [rcx + 0x28]
    "83b83002000005"           # 03eb  cmp dword ptr [rax + 0x230], 5
    "752c"                     # 03f2  jne 0x420
    "83b83402000004"           # 03f4  cmp dword ptr [rax + 0x234], 4
    "7523"                     # 03fb  jne 0x420
    "31d2"                     # 03fd  xor edx, edx
    "0f100411"                 # 03ff  movups xmm0, xmmword ptr [rcx + rdx]
    "0f11441420"               # 0403  movups xmmword ptr [rsp + rdx + 0x20], xmm0
    "83c210"                   # 0408  add edx, 0x10
    "81fa30010000"             # 040b  cmp edx, 0x130
    "72ec"                     # 0411  jb 0x3ff
    "488d4c2420"               # 0413  lea rcx, [rsp + 0x20]
    "488b4158"                 # 0418  mov rax, qword ptr [rcx + 0x58]
    "48894160"                 # 041c  mov qword ptr [rcx + 0x60], rax
    "e83bde1900"               # 0420  call 0x19e260
    "4881c458010000"           # 0425  add rsp, 0x158
    "c3"                       # 042c  ret
)

# Suppress the sale-of-contents warning only for PC cases.
EMPTY = bytes.fromhex(
    "488b41d0"                 # 0450  mov rax, qword ptr [rcx - 0x30]
    "83b83002000005"           # 0454  cmp dword ptr [rax + 0x230], 5
    "0f85dfb71900"             # 045b  jne 0x19bc40
    "83b83402000004"           # 0461  cmp dword ptr [rax + 0x234], 4
    "0f85d2b71900"             # 0468  jne 0x19bc40
    "b001"                     # 046e  mov al, 1
    "c3"                       # 0470  ret
)

# Exclude assembled PCs from the stock search using the worn-out path.
STOCK = bytes.fromhex(
    "488b4128"                 # 0480  mov rax, qword ptr [rcx + 0x28]
    "83b83002000005"           # 0484  cmp dword ptr [rax + 0x230], 5
    "0f859fd71900"             # 048b  jne 0x19dc30
    "83b83402000004"           # 0491  cmp dword ptr [rax + 0x234], 4
    "0f8592d71900"             # 0498  jne 0x19dc30
    "488b4158"                 # 049e  mov rax, qword ptr [rcx + 0x58]
    "483b4160"                 # 04a2  cmp rax, qword ptr [rcx + 0x60]
    "0f8484d71900"             # 04a6  je 0x19dc30
    "b801000000"               # 04ac  mov eax, 1
    "f20f2ac0"                 # 04b1  cvtsi2sd xmm0, eax
    "c3"                       # 04b5  ret
)

# Pass the new top-level PC to setup, retaining the parent for a nested PC.
ROOT = bytes.fromhex(
    "4883bc24e800000000"       # 04c0  cmp qword ptr [rsp + 0xe8], 0
    "0f85b1eb0000"             # 04c9  jne 0xf080
    "498b4128"                 # 04cf  mov rax, qword ptr [r9 + 0x28]
    "83b83002000005"           # 04d3  cmp dword ptr [rax + 0x230], 5
    "0f85a0eb0000"             # 04da  jne 0xf080
    "83b83402000004"           # 04e0  cmp dword ptr [rax + 0x234], 4
    "0f8593eb0000"             # 04e7  jne 0xf080
    "4d89c8"                   # 04ed  mov r8, r9
    "e98beb0000"               # 04f0  jmp 0xf080
)

# Keep the ordinary garage count independent of the replacement search.
COUNT = bytes.fromhex(
    "4885f6"                   # 0500  test rsi, rsi
    "0f8427d71900"             # 0503  je 0x19dc30
    "e972ffffff"               # 0509  jmp 0x480
)

ROUTINES = (
    (0x0, PLAN, 0x78),
    (0x210, MATCH, 0x448),
    (0x280, FETCH, 0x448),
    (0x3e0, PRICE, 0x158),
    (0x450, EMPTY, 0x0),
    (0x480, STOCK, 0x0),
    (0x4c0, ROOT, 0x0),
    (0x500, COUNT, 0x0),
)
EXTERNAL_REL32 = (
    0xd5, 0x222, 0x2da, 0x2f9, 0x421, 0x45d, 0x46a, 0x48d,
    0x49a, 0x4a8, 0x4cb, 0x4dc, 0x4e9, 0x4f1, 0x505,
)

def _u32(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def _redirect(buf, rva):
    for site, (original, offset) in CALLS.items():
        if rva and offset is None:
            buf[site - 0xc00:site - 0xc00 + 5] = b"\x90" * 5
        else:
            dest = rva + offset if rva else original
            struct.pack_into("<Bi", buf, site - 0xc00, 0xe8, dest - site - 5)


def add(data, checksum):
    """Append an RX section after the existing features and extend x64 unwind data."""
    buf = bytearray(data)
    count = struct.unpack_from("<H", buf, 0x13e)[0]
    header = 0x240 + 40 * count
    if header + 40 > 0x400 or any(buf[header:header + 40]):
        raise ValueError("No free section header")
    rva = _u32(buf, 0x188)
    code = bytearray(0x600)
    # .pdata has insufficient padding. Keep all entries sorted in a new
    # directory, leaving the previous directory intact for later upgrades.
    entries = buf[0x3fee00:0x3fee00 + _u32(buf, 0x1dc)]
    unwind = 0x540
    for start, body, frame in ROUTINES:
        code[start:start + len(body)] = body
        if frame:
            if frame <= 128:
                record = bytes([1, 4, 1, 0, 4, ((frame // 8 - 1) << 4) | 2, 0, 0])
            else:
                record = struct.pack("<6BH", 1, 7, 2, 0, 7, 1, frame // 8)
            code[unwind:unwind + 8] = record
            entries.extend(struct.pack("<III", rva + start, rva + start + len(body), rva + unwind))
            unwind += 8
    for pos in EXTERNAL_REL32:
        struct.pack_into("<i", code, pos, struct.unpack_from("<i", code, pos)[0] - rva)
    code[0x5e0:0x5e4] = buf[0x190:0x194]
    struct.pack_into("<II", buf, 0x1d8, rva + len(code), len(entries))
    code.extend(entries)
    size = len(code)
    raw = (size + 511) & ~511
    struct.pack_into("<8sIIIIIIHHI", buf, header, b".cases", size, rva, raw,
                     len(buf), 0, 0, 0, 0, 0x60000020)
    struct.pack_into("<H", buf, 0x13e, count + 1)
    struct.pack_into("<I", buf, 0x154, _u32(buf, 0x154) + raw)
    struct.pack_into("<I", buf, 0x188, rva + ((size + 4095) & ~4095))
    struct.pack_into("<I", buf, 0x190, checksum)
    _redirect(buf, rva)
    buf.extend(code.ljust(raw, b"\0"))
    return bytes(buf)


def strip(data):
    """Recover the verified base in memory before composing another feature."""
    count = struct.unpack_from("<H", data, 0x13e)[0] - 1
    header = 0x240 + 40 * count
    rva, raw, start = struct.unpack_from("<III", data, header + 12)
    buf = bytearray(data[:start])
    buf[header:header + 40] = bytes(40)
    struct.pack_into("<H", buf, 0x13e, count)
    struct.pack_into("<I", buf, 0x154, _u32(data, 0x154) - raw)
    struct.pack_into("<I", buf, 0x188, rva)
    struct.pack_into("<I", buf, 0x190, _u32(data, start + 0x5e0))
    struct.pack_into("<II", buf, 0x1d8, 0x437000, _u32(data, 0x2c0))
    _redirect(buf, 0)
    return bytes(buf)


RESULTS = {
    "v013": ("0ac7447d349aa789e9e1e090007e71a59a428df75b79aaced7f4fea6b29a82c9", 0x435ec4),
    "garage-power": ("8b2f7aa3b8a48e189fbb00696a9c1c0e8709b4ff433683618ba4eb8c8cb50d54", 0x437e29),
    "v4-power": ("02043b01822d61bb720007fd19e2896163a6ec70ee58e029c93561d662bd27e7", 0x43685c),
    "all-v5-power": ("b3b27bc6e25286601eab52540446c9728af8f6c943406cb0049702c51cc92caf", 0x43dc5d),
    "garage-v5-power": ("230a7c7a664915481e305bb1539f7fd92f5151c82a82c8fec21038f8510afb69", 0x43fbc2),
    "power": ("5cced239f2abe6ee7a4899217335ab286c1349c224cbea745816d88d2d9a455d", 0x43e61e),
    "text-power": ("84185847ac988c281e99aa95a06bf6f29d6be99b69ad1c248c68f503c8dc8528", 0x43c6b9),
    "original": ("15671631bdd545e8246912dacb26b13d5d77041bc0c6bd6a98bfc2a47664109f", 0x4378aa),
    "text": ("583871339fd1234c78f0320d0bb85c58f2939c6298a07ec89c4b2892962df380", 0x43d319),
    "v4": ("530538b95079660f802d88f515cb8b7d647de4d891f849de54f589db430a1f10", 0x43af64),
    "garage-v5": ("dd87c51dd0881401c0dfe9d3997d9ed85674a49ffca29ebb88ea42488cfd6e0d", 0x4343eb),
    "all-v5": ("7434c5eac8dc4da6103011fb4634d171656fa486217e44a17619426a175424a9", 0x442485),
    "garage": ("1ac79c8f8e94cd57f4bd38bc5e325a9ad5d4fe467b5bf5bf52dca5c3fbdf8a77", 0x43c8b1),
    "ui": ("533114f693f5d2c2fa6e5bfd0e69ef8ee67a245cca11782731daf8ae0db97563", 0x43a94c),
}
