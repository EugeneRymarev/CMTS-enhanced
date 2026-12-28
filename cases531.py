"""CMTS 5.3.1 x64 bulk PC case and motherboard transfers. Called only on hash-verified images.

The code listing uses offsets in .cases. Native destinations are game RVAs.
The planner writes only to its caller's stack. Each record holds relative
x, y, slot (three words), width and height (bytes, only used for drives).
"""
import struct

# Call site -> (original destination, new offset). FETCH now removes jobs
# before moving the vector, so the second job removal must be skipped.
CALLS = {
    0xc9ae: (0xe3d0, 0x230),
    0xec06: (0xd2c0, 0x2a0),
    0xec25: (0x1950c0, None),
    0xc9d5: (0x19e260, 0x420),
    0xd719: (0x19e260, 0x420),
    0xc9fd: (0x19bc40, 0x480),
    0xf2586: (0x19dc30, 0x4b0),
    0xf2422: (0x19dc30, 0x540),
    0xee21: (0xf080, 0x500),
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
    "0f87dd010000"             # 002a  ja 0x20d
    "4885d2"                   # 0030  test rdx, rdx
    "0f84d4010000"             # 0033  je 0x20d
    "488b4258"                 # 0039  mov rax, qword ptr [rdx + 0x58]
    "483b4260"                 # 003d  cmp rax, qword ptr [rdx + 0x60]
    "0f85c6010000"             # 0041  jne 0x20d
    "488b5228"                 # 0047  mov rdx, qword ptr [rdx + 0x28]
    "4885d2"                   # 004b  test rdx, rdx
    "0f84b9010000"             # 004e  je 0x20d
    "488b4928"                 # 0054  mov rcx, qword ptr [rcx + 0x28]
    "8b8230020000"             # 0058  mov eax, dword ptr [rdx + 0x230]
    "3b8130020000"             # 005e  cmp eax, dword ptr [rcx + 0x230]
    "0f85a3010000"             # 0064  jne 0x20d
    "83f806"                   # 006a  cmp eax, 6
    "7416"                     # 006d  je 0x85
    "83f805"                   # 006f  cmp eax, 5
    "0f8595010000"             # 0072  jne 0x20d
    "83ba3402000004"           # 0078  cmp dword ptr [rdx + 0x234], 4
    "0f8588010000"             # 007f  jne 0x20d
    "488b82a0010000"           # 0085  mov rax, qword ptr [rdx + 0x1a0]
    "4889442440"               # 008c  mov qword ptr [rsp + 0x40], rax
    "488b92a8010000"           # 0091  mov rdx, qword ptr [rdx + 0x1a8]
    "4889542448"               # 0098  mov qword ptr [rsp + 0x48], rdx
    "488b442430"               # 009d  mov rax, qword ptr [rsp + 0x30]
    "483b442438"               # 00a2  cmp rax, qword ptr [rsp + 0x38]
    "0f8459010000"             # 00a7  je 0x206
    "488b00"                   # 00ad  mov rax, qword ptr [rax]
    "4885c0"                   # 00b0  test rax, rax
    "0f8454010000"             # 00b3  je 0x20d
    "488b4828"                 # 00b9  mov rcx, qword ptr [rax + 0x28]
    "4885c9"                   # 00bd  test rcx, rcx
    "0f8447010000"             # 00c0  je 0x20d
    "48894c2450"               # 00c6  mov qword ptr [rsp + 0x50], rcx
    "31c0"                     # 00cb  xor eax, eax
    "89442460"                 # 00cd  mov dword ptr [rsp + 0x60], eax
    "488b542440"               # 00d1  mov rdx, qword ptr [rsp + 0x40]
    "483b542448"               # 00d6  cmp rdx, qword ptr [rsp + 0x48]
    "0f832c010000"             # 00db  jae 0x20d
    "4889542458"               # 00e1  mov qword ptr [rsp + 0x58], rdx
    "488b4c2450"               # 00e6  mov rcx, qword ptr [rsp + 0x50]
    "e8d07d1600"               # 00eb  call 0x167ec0
    "488b542458"               # 00f0  mov rdx, qword ptr [rsp + 0x58]
    "84c0"                     # 00f5  test al, al
    "0f84cf000000"             # 00f7  je 0x1cc
    "448b420c"                 # 00fd  mov r8d, dword ptr [rdx + 0xc]
    "448b4a10"                 # 0101  mov r9d, dword ptr [rdx + 0x10]
    "833a0a"                   # 0105  cmp dword ptr [rdx], 0xa
    "7513"                     # 0108  jne 0x11d
    "66837a3802"               # 010a  cmp word ptr [rdx + 0x38], 2
    "740c"                     # 010f  je 0x11d
    "488b442450"               # 0111  mov rax, qword ptr [rsp + 0x50]
    "448b00"                   # 0116  mov r8d, dword ptr [rax]
    "448b4804"                 # 0119  mov r9d, dword ptr [rax + 4]
    "4585c0"                   # 011d  test r8d, r8d
    "0f8ee7000000"             # 0120  jle 0x20d
    "4585c9"                   # 0126  test r9d, r9d
    "0f8ede000000"             # 0129  jle 0x20d
    "4181f8ff000000"           # 012f  cmp r8d, 0xff
    "0f87d1000000"             # 0136  ja 0x20d
    "4181f900020000"           # 013c  cmp r9d, 0x200
    "0f87c4000000"             # 0143  ja 0x20d
    "4531db"                   # 0149  xor r11d, r11d
    "438d040b"                 # 014c  lea eax, [r11 + r9]
    "3b4210"                   # 0150  cmp eax, dword ptr [rdx + 0x10]
    "7f77"                     # 0153  jg 0x1cc
    "4531d2"                   # 0155  xor r10d, r10d
    "438d0402"                 # 0158  lea eax, [r10 + r8]
    "3b420c"                   # 015c  cmp eax, dword ptr [rdx + 0xc]
    "7f65"                     # 015f  jg 0x1c6
    "488b4c2420"               # 0161  mov rcx, qword ptr [rsp + 0x20]
    "483b4c2428"               # 0166  cmp rcx, qword ptr [rsp + 0x28]
    "746f"                     # 016b  je 0x1dc
    "0fb74104"                 # 016d  movzx eax, word ptr [rcx + 4]
    "3b442460"                 # 0171  cmp eax, dword ptr [rsp + 0x60]
    "7549"                     # 0175  jne 0x1c0
    "833a0a"                   # 0177  cmp dword ptr [rdx], 0xa
    "7550"                     # 017a  jne 0x1cc
    "66837a3802"               # 017c  cmp word ptr [rdx + 0x38], 2
    "7449"                     # 0181  je 0x1cc
    "0fb701"                   # 0183  movzx eax, word ptr [rcx]
    "0fb65106"                 # 0186  movzx edx, byte ptr [rcx + 6]
    "01c2"                     # 018a  add edx, eax
    "4139d2"                   # 018c  cmp r10d, edx
    "7d2a"                     # 018f  jge 0x1bb
    "438d1402"                 # 0191  lea edx, [r10 + r8]
    "39c2"                     # 0195  cmp edx, eax
    "7e22"                     # 0197  jle 0x1bb
    "0fb74102"                 # 0199  movzx eax, word ptr [rcx + 2]
    "0fb65107"                 # 019d  movzx edx, byte ptr [rcx + 7]
    "01c2"                     # 01a1  add edx, eax
    "4139d3"                   # 01a3  cmp r11d, edx
    "7d13"                     # 01a6  jge 0x1bb
    "438d140b"                 # 01a8  lea edx, [r11 + r9]
    "39c2"                     # 01ac  cmp edx, eax
    "7e0b"                     # 01ae  jle 0x1bb
    "488b542458"               # 01b0  mov rdx, qword ptr [rsp + 0x58]
    "4183c20a"                 # 01b5  add r10d, 0xa
    "eb9d"                     # 01b9  jmp 0x158
    "488b542458"               # 01bb  mov rdx, qword ptr [rsp + 0x58]
    "4883c108"                 # 01c0  add rcx, 8
    "eba0"                     # 01c4  jmp 0x166
    "4183c30a"                 # 01c6  add r11d, 0xa
    "eb80"                     # 01ca  jmp 0x14c
    "4881c288000000"           # 01cc  add rdx, 0x88
    "ff442460"                 # 01d3  inc dword ptr [rsp + 0x60]
    "e9fafeffff"               # 01d7  jmp 0xd6
    "66448911"                 # 01dc  mov word ptr [rcx], r10w
    "6644895902"               # 01e0  mov word ptr [rcx + 2], r11w
    "8b442460"                 # 01e5  mov eax, dword ptr [rsp + 0x60]
    "66894104"                 # 01e9  mov word ptr [rcx + 4], ax
    "44884106"                 # 01ed  mov byte ptr [rcx + 6], r8b
    "44884907"                 # 01f1  mov byte ptr [rcx + 7], r9b
    "488344242808"             # 01f5  add qword ptr [rsp + 0x28], 8
    "488344243008"             # 01fb  add qword ptr [rsp + 0x30], 8
    "e997feffff"               # 0201  jmp 0x9d
    "b801000000"               # 0206  mov eax, 1
    "eb02"                     # 020b  jmp 0x20f
    "31c0"                     # 020d  xor eax, eax
    "4883c478"                 # 020f  add rsp, 0x78
    "c3"                       # 0213  ret
)

# Count only transferable assemblies in the replacement preview.
MATCH = bytes.fromhex(
    "4881ec48040000"           # 0230  sub rsp, 0x448
    "48894c2420"               # 0237  mov qword ptr [rsp + 0x20], rcx
    "4889542428"               # 023c  mov qword ptr [rsp + 0x28], rdx
    "e88ae10000"               # 0241  call 0xe3d0
    "84c0"                     # 0246  test al, al
    "743f"                     # 0248  je 0x289
    "488b4c2428"               # 024a  mov rcx, qword ptr [rsp + 0x28]
    "488b5128"                 # 024f  mov rdx, qword ptr [rcx + 0x28]
    "83ba3002000006"           # 0253  cmp dword ptr [rdx + 0x230], 6
    "7412"                     # 025a  je 0x26e
    "83ba3002000005"           # 025c  cmp dword ptr [rdx + 0x230], 5
    "7524"                     # 0263  jne 0x289
    "83ba3402000004"           # 0265  cmp dword ptr [rdx + 0x234], 4
    "751b"                     # 026c  jne 0x289
    "488b542420"               # 026e  mov rdx, qword ptr [rsp + 0x20]
    "488b92e8060000"           # 0273  mov rdx, qword ptr [rdx + 0x6e8]
    "4885d2"                   # 027a  test rdx, rdx
    "740a"                     # 027d  je 0x289
    "4c8d442440"               # 027f  lea r8, [rsp + 0x40]
    "e877fdffff"               # 0284  call 0
    "4881c448040000"           # 0289  add rsp, 0x448
    "c3"                       # 0290  ret
)

# Plan before acquisition. Remove jobs, relocate direct children, then swap
# the complete owning vectors and PSU efficiency. Nested items keep identity.
FETCH = bytes.fromhex(
    "4881ec48040000"           # 02a0  sub rsp, 0x448
    "48894c2420"               # 02a7  mov qword ptr [rsp + 0x20], rcx
    "4889542428"               # 02ac  mov qword ptr [rsp + 0x28], rdx
    "4c89442430"               # 02b1  mov qword ptr [rsp + 0x30], r8
    "488b4228"                 # 02b6  mov rax, qword ptr [rdx + 0x28]
    "83b83002000006"           # 02ba  cmp dword ptr [rax + 0x230], 6
    "7412"                     # 02c1  je 0x2d5
    "83b83002000005"           # 02c3  cmp dword ptr [rax + 0x230], 5
    "7536"                     # 02ca  jne 0x302
    "83b83402000004"           # 02cc  cmp dword ptr [rax + 0x234], 4
    "752d"                     # 02d3  jne 0x302
    "488b91e8060000"           # 02d5  mov rdx, qword ptr [rcx + 0x6e8]
    "488b4c2428"               # 02dc  mov rcx, qword ptr [rsp + 0x28]
    "4c8d442440"               # 02e1  lea r8, [rsp + 0x40]
    "e815fdffff"               # 02e6  call 0
    "84c0"                     # 02eb  test al, al
    "0f840d010000"             # 02ed  je 0x400
    "488b4c2420"               # 02f3  mov rcx, qword ptr [rsp + 0x20]
    "488b542428"               # 02f8  mov rdx, qword ptr [rsp + 0x28]
    "4c8b442430"               # 02fd  mov r8, qword ptr [rsp + 0x30]
    "e8b9cf0000"               # 0302  call 0xd2c0
    "4885c0"                   # 0307  test rax, rax
    "0f84f0000000"             # 030a  je 0x400
    "4889442438"               # 0310  mov qword ptr [rsp + 0x38], rax
    "488b542428"               # 0315  mov rdx, qword ptr [rsp + 0x28]
    "498d8d20010000"           # 031a  lea rcx, [r13 + 0x120]
    "e89a4d1900"               # 0321  call 0x1950c0
    "488b442438"               # 0326  mov rax, qword ptr [rsp + 0x38]
    "488b542428"               # 032b  mov rdx, qword ptr [rsp + 0x28]
    "488b4a28"                 # 0330  mov rcx, qword ptr [rdx + 0x28]
    "83b93002000006"           # 0334  cmp dword ptr [rcx + 0x230], 6
    "741a"                     # 033b  je 0x357
    "83b93002000005"           # 033d  cmp dword ptr [rcx + 0x230], 5
    "0f85b8000000"             # 0344  jne 0x402
    "83b93402000004"           # 034a  cmp dword ptr [rcx + 0x234], 4
    "0f85ab000000"             # 0351  jne 0x402
    "4c8b4258"                 # 0357  mov r8, qword ptr [rdx + 0x58]
    "4c3b4260"                 # 035b  cmp r8, qword ptr [rdx + 0x60]
    "0f849d000000"             # 035f  je 0x402
    "0fb74a56"                 # 0365  movzx ecx, word ptr [rdx + 0x56]
    "66894856"                 # 0369  mov word ptr [rax + 0x56], cx
    "488b4828"                 # 036d  mov rcx, qword ptr [rax + 0x28]
    "488b89a0010000"           # 0371  mov rcx, qword ptr [rcx + 0x1a0]
    "4c8d4c2440"               # 0378  lea r9, [rsp + 0x40]
    "4d8b10"                   # 037d  mov r10, qword ptr [r8]
    "450fb75904"               # 0380  movzx r11d, word ptr [r9 + 4]
    "6645895a54"               # 0385  mov word ptr [r10 + 0x54], r11w
    "4d69db88000000"           # 038a  imul r11, r11, 0x88
    "4901cb"                   # 0391  add r11, rcx
    "410fb711"                 # 0394  movzx edx, word ptr [r9]
    "41035304"                 # 0398  add edx, dword ptr [r11 + 4]
    "6641895250"               # 039c  mov word ptr [r10 + 0x50], dx
    "410fb75102"               # 03a1  movzx edx, word ptr [r9 + 2]
    "41035308"                 # 03a6  add edx, dword ptr [r11 + 8]
    "6641895252"               # 03aa  mov word ptr [r10 + 0x52], dx
    "488b542428"               # 03af  mov rdx, qword ptr [rsp + 0x28]
    "4983c108"                 # 03b4  add r9, 8
    "4983c008"                 # 03b8  add r8, 8
    "4c3b4260"                 # 03bc  cmp r8, qword ptr [rdx + 0x60]
    "72bb"                     # 03c0  jb 0x37d
    "0f104258"                 # 03c2  movups xmm0, xmmword ptr [rdx + 0x58]
    "0f104858"                 # 03c6  movups xmm1, xmmword ptr [rax + 0x58]
    "0f114a58"                 # 03ca  movups xmmword ptr [rdx + 0x58], xmm1
    "0f114058"                 # 03ce  movups xmmword ptr [rax + 0x58], xmm0
    "488b4868"                 # 03d2  mov rcx, qword ptr [rax + 0x68]
    "4c8b4268"                 # 03d6  mov r8, qword ptr [rdx + 0x68]
    "4c894068"                 # 03da  mov qword ptr [rax + 0x68], r8
    "48894a68"                 # 03de  mov qword ptr [rdx + 0x68], rcx
    "488b8ad8000000"           # 03e2  mov rcx, qword ptr [rdx + 0xd8]
    "4c8b80d8000000"           # 03e9  mov r8, qword ptr [rax + 0xd8]
    "488988d8000000"           # 03f0  mov qword ptr [rax + 0xd8], rcx
    "4c8982d8000000"           # 03f7  mov qword ptr [rdx + 0xd8], r8
    "eb02"                     # 03fe  jmp 0x402
    "31c0"                     # 0400  xor eax, eax
    "4881c448040000"           # 0402  add rsp, 0x448
    "c3"                       # 0409  ret
)

# Evaluate a non-owning, empty view for preview and affordability checks.
PRICE = bytes.fromhex(
    "4881ec58010000"           # 0420  sub rsp, 0x158
    "488b4128"                 # 0427  mov rax, qword ptr [rcx + 0x28]
    "83b83002000006"           # 042b  cmp dword ptr [rax + 0x230], 6
    "7412"                     # 0432  je 0x446
    "83b83002000005"           # 0434  cmp dword ptr [rax + 0x230], 5
    "752c"                     # 043b  jne 0x469
    "83b83402000004"           # 043d  cmp dword ptr [rax + 0x234], 4
    "7523"                     # 0444  jne 0x469
    "31d2"                     # 0446  xor edx, edx
    "0f100411"                 # 0448  movups xmm0, xmmword ptr [rcx + rdx]
    "0f11441420"               # 044c  movups xmmword ptr [rsp + rdx + 0x20], xmm0
    "83c210"                   # 0451  add edx, 0x10
    "81fa30010000"             # 0454  cmp edx, 0x130
    "72ec"                     # 045a  jb 0x448
    "488d4c2420"               # 045c  lea rcx, [rsp + 0x20]
    "488b4158"                 # 0461  mov rax, qword ptr [rcx + 0x58]
    "48894160"                 # 0465  mov qword ptr [rcx + 0x60], rax
    "e8f2dd1900"               # 0469  call 0x19e260
    "4881c458010000"           # 046e  add rsp, 0x158
    "c3"                       # 0475  ret
)

# Suppress the sale-of-contents warning for cases and motherboards.
EMPTY = bytes.fromhex(
    "488b41d0"                 # 0480  mov rax, qword ptr [rcx - 0x30]
    "83b83002000006"           # 0484  cmp dword ptr [rax + 0x230], 6
    "741a"                     # 048b  je 0x4a7
    "83b83002000005"           # 048d  cmp dword ptr [rax + 0x230], 5
    "0f85a6b71900"             # 0494  jne 0x19bc40
    "83b83402000004"           # 049a  cmp dword ptr [rax + 0x234], 4
    "0f8599b71900"             # 04a1  jne 0x19bc40
    "b001"                     # 04a7  mov al, 1
    "c3"                       # 04a9  ret
)

# Exclude populated items from the stock search using the worn-out path.
STOCK = bytes.fromhex(
    "488b4128"                 # 04b0  mov rax, qword ptr [rcx + 0x28]
    "83b83002000006"           # 04b4  cmp dword ptr [rax + 0x230], 6
    "741a"                     # 04bb  je 0x4d7
    "83b83002000005"           # 04bd  cmp dword ptr [rax + 0x230], 5
    "0f8566d71900"             # 04c4  jne 0x19dc30
    "83b83402000004"           # 04ca  cmp dword ptr [rax + 0x234], 4
    "0f8559d71900"             # 04d1  jne 0x19dc30
    "488b4158"                 # 04d7  mov rax, qword ptr [rcx + 0x58]
    "483b4160"                 # 04db  cmp rax, qword ptr [rcx + 0x60]
    "0f844bd71900"             # 04df  je 0x19dc30
    "b801000000"               # 04e5  mov eax, 1
    "f20f2ac0"                 # 04ea  cvtsi2sd xmm0, eax
    "c3"                       # 04ee  ret
)

# Pass the new top-level PC to setup, retaining the parent for a nested PC.
ROOT = bytes.fromhex(
    "4883bc24e800000000"       # 0500  cmp qword ptr [rsp + 0xe8], 0
    "0f8571eb0000"             # 0509  jne 0xf080
    "498b4128"                 # 050f  mov rax, qword ptr [r9 + 0x28]
    "83b83002000006"           # 0513  cmp dword ptr [rax + 0x230], 6
    "741a"                     # 051a  je 0x536
    "83b83002000005"           # 051c  cmp dword ptr [rax + 0x230], 5
    "0f8557eb0000"             # 0523  jne 0xf080
    "83b83402000004"           # 0529  cmp dword ptr [rax + 0x234], 4
    "0f854aeb0000"             # 0530  jne 0xf080
    "4d89c8"                   # 0536  mov r8, r9
    "e942eb0000"               # 0539  jmp 0xf080
)

# Keep the ordinary garage count independent of the replacement search.
COUNT = bytes.fromhex(
    "4885f6"                   # 0540  test rsi, rsi
    "0f84e7d61900"             # 0543  je 0x19dc30
    "e962ffffff"               # 0549  jmp 0x4b0
)

ROUTINES = (
    (0x0, PLAN, 0x78),
    (0x230, MATCH, 0x448),
    (0x2a0, FETCH, 0x448),
    (0x420, PRICE, 0x158),
    (0x480, EMPTY, 0x0),
    (0x4b0, STOCK, 0x0),
    (0x500, ROOT, 0x0),
    (0x540, COUNT, 0x0),
)
EXTERNAL_REL32 = (
    0xec, 0x242, 0x303, 0x322, 0x46a, 0x496, 0x4a3, 0x4c6,
    0x4d3, 0x4e1, 0x50b, 0x525, 0x532, 0x53a, 0x545,
)

# Exact 0.1.4 payload for retaining the installed cases-only revision when
# applying unrelated fixes. See tag v0.1.4 for its annotated listing.
OLD_CALLS = {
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
OLD_ROUTINES = (
    (0x0, bytes.fromhex(
        "4883ec784c894424204c89442428488b415848894424304c8b49604c894c24384929c14981f90004"
        "00000f87b80100004885d20f84af010000488b4258483b42600f85a1010000488b52284885d20f84"
        "9401000083ba34020000040f858701000083ba30020000050f857a010000488b82a0010000488944"
        "2440488b92a80100004889542448488b442430483b4424380f844b010000488b004885c00f844601"
        "0000488b48284885c90f843901000048894c245031c089442460488b542440483b5424480f831e01"
        "00004889542458488b4c2450e8e77d1600488b54245884c00f84c1000000448b420c448b4a10833a"
        "0a750c488b442450448b00448b48044585c00f8ee00000004585c90f8ed70000004181f8ff000000"
        "0f87ca0000004181f9000200000f87bd0000004531db438d040b3b42107f704531d2438d04023b42"
        "0c7f5e488b4c2420483b4c242874680fb741043b4424607542833a0a75490fb7010fb6510601c241"
        "39d27d2a438d140239c27e220fb741020fb6510701c24139d37d13438d140b39c27e0b488b542458"
        "4183c20aeba4488b5424584883c108eba74183c30aeb874881c288000000ff442460e908ffffff66"
        "44891166448959028b442460668941044488410644884907488344242808488344243008e9a5feff"
        "ffb801000000eb0231c04883c478c3"
    ), 0x78),
    (0x210, bytes.fromhex(
        "4881ec4804000048894c24204889542428e8aae1000084c07436488b4c2428488b512883ba300200"
        "0005752483ba3402000004751b488b542420488b92e80600004885d2740a4c8d442440e8a0fdffff"
        "4881c448040000c3"
    ), 0x448),
    (0x280, bytes.fromhex(
        "4881ec4804000048894c242048895424284c89442430488b422883b83002000005753683b8340200"
        "0004752d488b91e8060000488b4c24284c8d442440e83efdffff84c00f84f7000000488b4c242048"
        "8b5424284c8b442430e8e2cf00004885c00f84da0000004889442438488b542428498d8d20010000"
        "e8c34d1900488b442438488b542428488b4a2883b934020000040f85ab0000004c8b42584c3b4260"
        "0f849d0000000fb74a5666894856488b4828488b89a00100004c8d4c24404d8b10450fb759046645"
        "895a544d69db880000004901cb410fb711410353046641895250410fb75102410353086641895252"
        "488b5424284983c1084983c0084c3b426072bb0f1042580f1048580f114a580f114058488b48684c"
        "8b42684c89406848894a68488b8ad80000004c8b80d8000000488988d80000004c8982d8000000eb"
        "0231c04881c448040000c3"
    ), 0x448),
    (0x3e0, bytes.fromhex(
        "4881ec58010000488b412883b83002000005752c83b83402000004752331d20f1004110f11441420"
        "83c21081fa3001000072ec488d4c2420488b415848894160e83bde19004881c458010000c3"
    ), 0x158),
    (0x450, bytes.fromhex(
        "488b41d083b830020000050f85dfb7190083b834020000040f85d2b71900b001c3"
    ), 0x0),
    (0x480, bytes.fromhex(
        "488b412883b830020000050f859fd7190083b834020000040f8592d71900488b4158483b41600f84"
        "84d71900b801000000f20f2ac0c3"
    ), 0x0),
    (0x4c0, bytes.fromhex(
        "4883bc24e8000000000f85b1eb0000498b412883b830020000050f85a0eb000083b834020000040f"
        "8593eb00004d89c8e98beb0000"
    ), 0x0),
    (0x500, bytes.fromhex(
        "4885f60f8427d71900e972ffffff"
    ), 0x0),
)
OLD_EXTERNAL_REL32 = (
    0xd5, 0x222, 0x2da, 0x2f9, 0x421, 0x45d, 0x46a, 0x48d,
    0x49a, 0x4a8, 0x4cb, 0x4dc, 0x4e9, 0x4f1, 0x505,
)
OLD_RESULTS = {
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


def _u32(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def _redirect(buf, rva, calls=CALLS):
    for site, (original, offset) in calls.items():
        if rva and offset is None:
            buf[site - 0xc00:site - 0xc00 + 5] = b"\x90" * 5
        else:
            dest = rva + offset if rva else original
            struct.pack_into("<Bi", buf, site - 0xc00, 0xe8, dest - site - 5)


def add(data, checksum, *, legacy=False):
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
    unwind = 0x540 if legacy else 0x560
    for start, body, frame in (OLD_ROUTINES if legacy else ROUTINES):
        code[start:start + len(body)] = body
        if frame:
            if frame <= 128:
                record = bytes([1, 4, 1, 0, 4, ((frame // 8 - 1) << 4) | 2, 0, 0])
            else:
                record = struct.pack("<6BH", 1, 7, 2, 0, 7, 1, frame // 8)
            code[unwind:unwind + 8] = record
            entries.extend(struct.pack("<III", rva + start, rva + start + len(body), rva + unwind))
            unwind += 8
    for pos in (OLD_EXTERNAL_REL32 if legacy else EXTERNAL_REL32):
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
    _redirect(buf, rva, OLD_CALLS if legacy else CALLS)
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
    "v013": ("d6c893f849b8027a23875df2cecf54bf9159e8e45e2b9fed9ebf5c78ac59dd08", 0x43979a),
    "garage-power": ("309963eda079f815c21cbd539df915298a29519f64c1b87ef4f7a9fb0f85230f", 0x43b6ff),
    "v4-power": ("80c71740d7d8c130af1673eec0cefed03218aee60a9f8338fb3940d14746bd2b", 0x43a132),
    "all-v5-power": ("568028ee4b13fea45d2eb8aa1ee5db6812d3b7e901c3b9f08e01f31f46828095", 0x441533),
    "garage-v5-power": ("07d0cd925535dc9551826b2dff5164db6f81867f50437a2478a44ea7757e89ba", 0x443498),
    "power": ("07fba4f6cc5bc3d3235ff41a6a4757dbb9f8d62a71aaae3804ec0d394acda40e", 0x439e75),
    "text-power": ("74d154f2192f7f9eb424b16a98087383a4b1002aa919ccfe8c27d4b0a4ffd634", 0x437f10),
    "original": ("6f91ea0348b64d2739a7848224f6e7ec31399ef0f87c3982ee66fe8f9a5e70c4", 0x4350e1),
    "text": ("03953a7d44e1bc2fe251b011e4458c1bae2e9616955793df3355a58dc1088cf2", 0x438b70),
    "v4": ("94cce66fbd6c9660f88340837793f917fe3c00f82ba744c044f20f6d4712dac2", 0x43e83a),
    "garage-v5": ("c2c9dc658ecb9558e26dfaacc132de2d9c5e88845aee07fb5869d8c641608e96", 0x437cc1),
    "all-v5": ("b243e1883c785693439639bacfe254263be9ab0ea0371ea6713a229575178257", 0x435d5c),
    "garage": ("f06d0d48e920a7f07dbcd89cf997907b5c10f331e45a00ffcc0a51856109d797", 0x440187),
    "ui": ("76c59842e01ac55ed0175f98a35ae9b45f2114479293c85f9622f336ff517752", 0x43e222),
}
