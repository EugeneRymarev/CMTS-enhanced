"""CMTS 5.3.1 x64 bulk PC case and motherboard transfers. Called only on hash-verified images.

The code listing uses offsets in .cases. Native destinations are game RVAs.
The planner writes only to its caller's stack. Each record holds relative
x, y, slot (three words), two scratch bytes (drive size or matching state).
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
# Mark unplaced case parts with slot -1 and keep scanning later children.
PLAN = bytes.fromhex(
    "4883ec78"                 # 0000  sub rsp, 0x78
    "4c89442420"               # 0004  mov qword ptr [rsp + 0x20], r8
    "4c89442428"               # 0009  mov qword ptr [rsp + 0x28], r8
    "488b4158"                 # 000e  mov rax, qword ptr [rcx + 0x58]
    "4889442430"               # 0012  mov qword ptr [rsp + 0x30], rax
    "4c8b4960"                 # 0017  mov r9, qword ptr [rcx + 0x60]
    "4c894c2438"               # 001b  mov qword ptr [rsp + 0x38], r9
    "4929c1"                   # 0020  sub r9, rax
    "41f6c107"                 # 0023  test r9b, 7
    "754a"                     # 0027  jne 0x73
    "4981f900040000"           # 0029  cmp r9, 0x400
    "7741"                     # 0030  ja 0x73
    "4885d2"                   # 0032  test rdx, rdx
    "743c"                     # 0035  je 0x73
    "488b4258"                 # 0037  mov rax, qword ptr [rdx + 0x58]
    "483b4260"                 # 003b  cmp rax, qword ptr [rdx + 0x60]
    "7532"                     # 003f  jne 0x73
    "488b5228"                 # 0041  mov rdx, qword ptr [rdx + 0x28]
    "4885d2"                   # 0045  test rdx, rdx
    "7429"                     # 0048  je 0x73
    "488b4928"                 # 004a  mov rcx, qword ptr [rcx + 0x28]
    "8b8230020000"             # 004e  mov eax, dword ptr [rdx + 0x230]
    "3b8130020000"             # 0054  cmp eax, dword ptr [rcx + 0x230]
    "7517"                     # 005a  jne 0x73
    "83f806"                   # 005c  cmp eax, 6
    "0f84b1010000"             # 005f  je 0x216
    "83f805"                   # 0065  cmp eax, 5
    "7509"                     # 0068  jne 0x73
    "83ba3402000004"           # 006a  cmp dword ptr [rdx + 0x234], 4
    "7407"                     # 0071  je 0x7a
    "31c0"                     # 0073  xor eax, eax
    "4883c478"                 # 0075  add rsp, 0x78
    "c3"                       # 0079  ret
    "488b82a0010000"           # 007a  mov rax, qword ptr [rdx + 0x1a0]
    "4889442440"               # 0081  mov qword ptr [rsp + 0x40], rax
    "488b92a8010000"           # 0086  mov rdx, qword ptr [rdx + 0x1a8]
    "4889542448"               # 008d  mov qword ptr [rsp + 0x48], rdx
    "488b442430"               # 0092  mov rax, qword ptr [rsp + 0x30]
    "483b442438"               # 0097  cmp rax, qword ptr [rsp + 0x38]
    "0f846a010000"             # 009c  je 0x20c
    "488b00"                   # 00a2  mov rax, qword ptr [rax]
    "4885c0"                   # 00a5  test rax, rax
    "74c9"                     # 00a8  je 0x73
    "488b4828"                 # 00aa  mov rcx, qword ptr [rax + 0x28]
    "4885c9"                   # 00ae  test rcx, rcx
    "74c0"                     # 00b1  je 0x73
    "48894c2450"               # 00b3  mov qword ptr [rsp + 0x50], rcx
    "31c0"                     # 00b8  xor eax, eax
    "89442460"                 # 00ba  mov dword ptr [rsp + 0x60], eax
    "488b542440"               # 00be  mov rdx, qword ptr [rsp + 0x40]
    "483b542448"               # 00c3  cmp rdx, qword ptr [rsp + 0x48]
    "7211"                     # 00c8  jb 0xdb
    "488b4c2428"               # 00ca  mov rcx, qword ptr [rsp + 0x28]
    "48c701ffffffff"           # 00cf  mov qword ptr [rcx], 0xffffffffffffffff
    "e920010000"               # 00d6  jmp 0x1fb
    "4889542458"               # 00db  mov qword ptr [rsp + 0x58], rdx
    "488b4c2450"               # 00e0  mov rcx, qword ptr [rsp + 0x50]
    "e8d67d1600"               # 00e5  call 0x167ec0
    "488b542458"               # 00ea  mov rdx, qword ptr [rsp + 0x58]
    "84c0"                     # 00ef  test al, al
    "0f84cf000000"             # 00f1  je 0x1c6
    "448b420c"                 # 00f7  mov r8d, dword ptr [rdx + 0xc]
    "448b4a10"                 # 00fb  mov r9d, dword ptr [rdx + 0x10]
    "833a0a"                   # 00ff  cmp dword ptr [rdx], 0xa
    "752d"                     # 0102  jne 0x131
    "66837a3802"               # 0104  cmp word ptr [rdx + 0x38], 2
    "7426"                     # 0109  je 0x131
    "488b442450"               # 010b  mov rax, qword ptr [rsp + 0x50]
    "448b00"                   # 0110  mov r8d, dword ptr [rax]
    "448b4804"                 # 0113  mov r9d, dword ptr [rax + 4]
    "4181f8ff000000"           # 0117  cmp r8d, 0xff
    "0f87a2000000"             # 011e  ja 0x1c6
    "4181f9ff000000"           # 0124  cmp r9d, 0xff
    "0f8795000000"             # 012b  ja 0x1c6
    "4585c0"                   # 0131  test r8d, r8d
    "0f8e39ffffff"             # 0134  jle 0x73
    "4585c9"                   # 013a  test r9d, r9d
    "0f8e30ffffff"             # 013d  jle 0x73
    "4531db"                   # 0143  xor r11d, r11d
    "438d040b"                 # 0146  lea eax, [r11 + r9]
    "3b4210"                   # 014a  cmp eax, dword ptr [rdx + 0x10]
    "7f77"                     # 014d  jg 0x1c6
    "4531d2"                   # 014f  xor r10d, r10d
    "438d0402"                 # 0152  lea eax, [r10 + r8]
    "3b420c"                   # 0156  cmp eax, dword ptr [rdx + 0xc]
    "7f65"                     # 0159  jg 0x1c0
    "488b4c2420"               # 015b  mov rcx, qword ptr [rsp + 0x20]
    "483b4c2428"               # 0160  cmp rcx, qword ptr [rsp + 0x28]
    "747b"                     # 0165  je 0x1e2
    "0fb74104"                 # 0167  movzx eax, word ptr [rcx + 4]
    "3b442460"                 # 016b  cmp eax, dword ptr [rsp + 0x60]
    "7549"                     # 016f  jne 0x1ba
    "833a0a"                   # 0171  cmp dword ptr [rdx], 0xa
    "7550"                     # 0174  jne 0x1c6
    "66837a3802"               # 0176  cmp word ptr [rdx + 0x38], 2
    "7449"                     # 017b  je 0x1c6
    "0fb701"                   # 017d  movzx eax, word ptr [rcx]
    "0fb65106"                 # 0180  movzx edx, byte ptr [rcx + 6]
    "01c2"                     # 0184  add edx, eax
    "4139d2"                   # 0186  cmp r10d, edx
    "7d2a"                     # 0189  jge 0x1b5
    "438d1402"                 # 018b  lea edx, [r10 + r8]
    "39c2"                     # 018f  cmp edx, eax
    "7e22"                     # 0191  jle 0x1b5
    "0fb74102"                 # 0193  movzx eax, word ptr [rcx + 2]
    "0fb65107"                 # 0197  movzx edx, byte ptr [rcx + 7]
    "01c2"                     # 019b  add edx, eax
    "4139d3"                   # 019d  cmp r11d, edx
    "7d13"                     # 01a0  jge 0x1b5
    "438d140b"                 # 01a2  lea edx, [r11 + r9]
    "39c2"                     # 01a6  cmp edx, eax
    "7e0b"                     # 01a8  jle 0x1b5
    "488b542458"               # 01aa  mov rdx, qword ptr [rsp + 0x58]
    "4183c20a"                 # 01af  add r10d, 0xa
    "eb9d"                     # 01b3  jmp 0x152
    "488b542458"               # 01b5  mov rdx, qword ptr [rsp + 0x58]
    "4883c108"                 # 01ba  add rcx, 8
    "eba0"                     # 01be  jmp 0x160
    "4183c30a"                 # 01c0  add r11d, 0xa
    "eb80"                     # 01c4  jmp 0x146
    "4881c288000000"           # 01c6  add rdx, 0x88
    "ff442460"                 # 01cd  inc dword ptr [rsp + 0x60]
    "66837c2460ff"             # 01d1  cmp word ptr [rsp + 0x60], -1
    "0f8496feffff"             # 01d7  je 0x73
    "e9e1feffff"               # 01dd  jmp 0xc3
    "66448911"                 # 01e2  mov word ptr [rcx], r10w
    "6644895902"               # 01e6  mov word ptr [rcx + 2], r11w
    "8b442460"                 # 01eb  mov eax, dword ptr [rsp + 0x60]
    "66894104"                 # 01ef  mov word ptr [rcx + 4], ax
    "44884106"                 # 01f3  mov byte ptr [rcx + 6], r8b
    "44884907"                 # 01f7  mov byte ptr [rcx + 7], r9b
    "488344242808"             # 01fb  add qword ptr [rsp + 0x28], 8
    "488344243008"             # 0201  add qword ptr [rsp + 0x30], 8
    "e986feffff"               # 0207  jmp 0x92
    "b801000000"               # 020c  mov eax, 1
    "4883c478"                 # 0211  add rsp, 0x78
    "c3"                       # 0215  ret
    "488b4c2430"               # 0216  mov rcx, qword ptr [rsp + 0x30]
    "4c8b4c2438"               # 021b  mov r9, qword ptr [rsp + 0x38]
    "e8db030000"               # 0220  call 0x600
    "ebea"                     # 0225  jmp 0x211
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
    "0f8421010000"             # 02ed  je 0x414
    "488b4c2420"               # 02f3  mov rcx, qword ptr [rsp + 0x20]
    "488b542428"               # 02f8  mov rdx, qword ptr [rsp + 0x28]
    "4c8b442430"               # 02fd  mov r8, qword ptr [rsp + 0x30]
    "e8b9cf0000"               # 0302  call 0xd2c0
    "4885c0"                   # 0307  test rax, rax
    "0f8404010000"             # 030a  je 0x414
    "4889442438"               # 0310  mov qword ptr [rsp + 0x38], rax
    "488b542428"               # 0315  mov rdx, qword ptr [rsp + 0x28]
    "498d8d20010000"           # 031a  lea rcx, [r13 + 0x120]
    "e89a4d1900"               # 0321  call 0x1950c0
    "488b4c2420"               # 0326  mov rcx, qword ptr [rsp + 0x20]
    "488b542428"               # 032b  mov rdx, qword ptr [rsp + 0x28]
    "4c8d442440"               # 0330  lea r8, [rsp + 0x40]
    "e8c6040000"               # 0335  call 0x800
    "488b442438"               # 033a  mov rax, qword ptr [rsp + 0x38]
    "488b542428"               # 033f  mov rdx, qword ptr [rsp + 0x28]
    "488b4a28"                 # 0344  mov rcx, qword ptr [rdx + 0x28]
    "83b93002000006"           # 0348  cmp dword ptr [rcx + 0x230], 6
    "741a"                     # 034f  je 0x36b
    "83b93002000005"           # 0351  cmp dword ptr [rcx + 0x230], 5
    "0f85b8000000"             # 0358  jne 0x416
    "83b93402000004"           # 035e  cmp dword ptr [rcx + 0x234], 4
    "0f85ab000000"             # 0365  jne 0x416
    "4c8b4258"                 # 036b  mov r8, qword ptr [rdx + 0x58]
    "4c3b4260"                 # 036f  cmp r8, qword ptr [rdx + 0x60]
    "0f849d000000"             # 0373  je 0x416
    "0fb74a56"                 # 0379  movzx ecx, word ptr [rdx + 0x56]
    "66894856"                 # 037d  mov word ptr [rax + 0x56], cx
    "488b4828"                 # 0381  mov rcx, qword ptr [rax + 0x28]
    "488b89a0010000"           # 0385  mov rcx, qword ptr [rcx + 0x1a0]
    "4c8d4c2440"               # 038c  lea r9, [rsp + 0x40]
    "4d8b10"                   # 0391  mov r10, qword ptr [r8]
    "450fb75904"               # 0394  movzx r11d, word ptr [r9 + 4]
    "6645895a54"               # 0399  mov word ptr [r10 + 0x54], r11w
    "4d69db88000000"           # 039e  imul r11, r11, 0x88
    "4901cb"                   # 03a5  add r11, rcx
    "410fb711"                 # 03a8  movzx edx, word ptr [r9]
    "41035304"                 # 03ac  add edx, dword ptr [r11 + 4]
    "6641895250"               # 03b0  mov word ptr [r10 + 0x50], dx
    "410fb75102"               # 03b5  movzx edx, word ptr [r9 + 2]
    "41035308"                 # 03ba  add edx, dword ptr [r11 + 8]
    "6641895252"               # 03be  mov word ptr [r10 + 0x52], dx
    "488b542428"               # 03c3  mov rdx, qword ptr [rsp + 0x28]
    "4983c108"                 # 03c8  add r9, 8
    "4983c008"                 # 03cc  add r8, 8
    "4c3b4260"                 # 03d0  cmp r8, qword ptr [rdx + 0x60]
    "72bb"                     # 03d4  jb 0x391
    "0f104258"                 # 03d6  movups xmm0, xmmword ptr [rdx + 0x58]
    "0f104858"                 # 03da  movups xmm1, xmmword ptr [rax + 0x58]
    "0f114a58"                 # 03de  movups xmmword ptr [rdx + 0x58], xmm1
    "0f114058"                 # 03e2  movups xmmword ptr [rax + 0x58], xmm0
    "488b4868"                 # 03e6  mov rcx, qword ptr [rax + 0x68]
    "4c8b4268"                 # 03ea  mov r8, qword ptr [rdx + 0x68]
    "4c894068"                 # 03ee  mov qword ptr [rax + 0x68], r8
    "48894a68"                 # 03f2  mov qword ptr [rdx + 0x68], rcx
    "488b8ad8000000"           # 03f6  mov rcx, qword ptr [rdx + 0xd8]
    "4c8b80d8000000"           # 03fd  mov r8, qword ptr [rax + 0xd8]
    "488988d8000000"           # 0404  mov qword ptr [rax + 0xd8], rcx
    "4c8982d8000000"           # 040b  mov qword ptr [rdx + 0xd8], r8
    "eb02"                     # 0412  jmp 0x416
    "31c0"                     # 0414  xor eax, eax
    "4881c448040000"           # 0416  add rsp, 0x448
    "c3"                       # 041d  ret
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

# Match motherboard parts to compatible slots with an augmenting path. The
# queue at rsp+0x60 holds up to 128 part indices. Each record stores a slot
# (-1 for garage), predecessor and visit stamp. Earlier items win ties.
# Reassigning a flexible part can free the only slot for a later part.
BOARD_PLAN = bytes.fromhex(
    "4881ece8000000"           # 0600  sub rsp, 0xe8
    "48894c2420"               # 0607  mov qword ptr [rsp + 0x20], rcx
    "4c89442428"               # 060c  mov qword ptr [rsp + 0x28], r8
    "4929c9"                   # 0611  sub r9, rcx
    "41f7c107000000"           # 0614  test r9d, 7
    "0f8558010000"             # 061b  jne 0x779
    "41c1e903"                 # 0621  shr r9d, 3
    "44894c2430"               # 0625  mov dword ptr [rsp + 0x30], r9d
    "488b82a0010000"           # 062a  mov rax, qword ptr [rdx + 0x1a0]
    "4889442438"               # 0631  mov qword ptr [rsp + 0x38], rax
    "488b92a8010000"           # 0636  mov rdx, qword ptr [rdx + 0x1a8]
    "4829c2"                   # 063d  sub rdx, rax
    "4889d0"                   # 0640  mov rax, rdx
    "31d2"                     # 0643  xor edx, edx
    "b988000000"               # 0645  mov ecx, 0x88
    "48f7f1"                   # 064a  div rcx
    "85d2"                     # 064d  test edx, edx
    "0f8524010000"             # 064f  jne 0x779
    "483dff7f0000"             # 0655  cmp rax, 0x7fff
    "0f8718010000"             # 065b  ja 0x779
    "89442440"                 # 0661  mov dword ptr [rsp + 0x40], eax
    "31c0"                     # 0665  xor eax, eax
    "3b442430"                 # 0667  cmp eax, dword ptr [rsp + 0x30]
    "0f840c010000"             # 066b  je 0x77d
    "89442444"                 # 0671  mov dword ptr [rsp + 0x44], eax
    "4c8b442428"               # 0675  mov r8, qword ptr [rsp + 0x28]
    "49c704c000000000"         # 067a  mov qword ptr [r8 + rax*8], 0
    "6641c744c004ffff"         # 0682  mov word ptr [r8 + rax*8 + 4], 0xffff
    "88442460"                 # 068a  mov byte ptr [rsp + 0x60], al
    "c744244801000000"         # 068e  mov dword ptr [rsp + 0x48], 1
    "c744244c00000000"         # 0696  mov dword ptr [rsp + 0x4c], 0
    "8b44244c"                 # 069e  mov eax, dword ptr [rsp + 0x4c]
    "3b442448"                 # 06a2  cmp eax, dword ptr [rsp + 0x48]
    "0f83c2000000"             # 06a6  jae 0x76e
    "ff44244c"                 # 06ac  inc dword ptr [rsp + 0x4c]
    "0fb6440460"               # 06b0  movzx eax, byte ptr [rsp + rax + 0x60]
    "89442450"                 # 06b5  mov dword ptr [rsp + 0x50], eax
    "488b4c2420"               # 06b9  mov rcx, qword ptr [rsp + 0x20]
    "488b0cc1"                 # 06be  mov rcx, qword ptr [rcx + rax*8]
    "4885c9"                   # 06c2  test rcx, rcx
    "0f84ae000000"             # 06c5  je 0x779
    "488b4928"                 # 06cb  mov rcx, qword ptr [rcx + 0x28]
    "4885c9"                   # 06cf  test rcx, rcx
    "0f84a1000000"             # 06d2  je 0x779
    "48894c2458"               # 06d8  mov qword ptr [rsp + 0x58], rcx
    "31c0"                     # 06dd  xor eax, eax
    "3b442440"                 # 06df  cmp eax, dword ptr [rsp + 0x40]
    "73b9"                     # 06e3  jae 0x69e
    "89442454"                 # 06e5  mov dword ptr [rsp + 0x54], eax
    "69d088000000"             # 06e9  imul edx, eax, 0x88
    "4803542438"               # 06ef  add rdx, qword ptr [rsp + 0x38]
    "488b4c2458"               # 06f4  mov rcx, qword ptr [rsp + 0x58]
    "e8c2771600"               # 06f9  call 0x167ec0
    "84c0"                     # 06fe  test al, al
    "7445"                     # 0700  je 0x747
    "4c8b442428"               # 0702  mov r8, qword ptr [rsp + 0x28]
    "8b542454"                 # 0707  mov edx, dword ptr [rsp + 0x54]
    "448b4c2444"               # 070b  mov r9d, dword ptr [rsp + 0x44]
    "31c0"                     # 0710  xor eax, eax
    "4439c8"                   # 0712  cmp eax, r9d
    "7438"                     # 0715  je 0x74f
    "66413954c004"             # 0717  cmp word ptr [r8 + rax*8 + 4], dx
    "7404"                     # 071d  je 0x723
    "ffc0"                     # 071f  inc eax
    "ebef"                     # 0721  jmp 0x712
    "41ffc1"                   # 0723  inc r9d
    "45384cc007"               # 0726  cmp byte ptr [r8 + rax*8 + 7], r9b
    "741a"                     # 072b  je 0x747
    "45884cc007"               # 072d  mov byte ptr [r8 + rax*8 + 7], r9b
    "8b4c2450"                 # 0732  mov ecx, dword ptr [rsp + 0x50]
    "41884cc006"               # 0736  mov byte ptr [r8 + rax*8 + 6], cl
    "8b4c2448"                 # 073b  mov ecx, dword ptr [rsp + 0x48]
    "88440c60"                 # 073f  mov byte ptr [rsp + rcx + 0x60], al
    "ff442448"                 # 0743  inc dword ptr [rsp + 0x48]
    "8b442454"                 # 0747  mov eax, dword ptr [rsp + 0x54]
    "ffc0"                     # 074b  inc eax
    "eb90"                     # 074d  jmp 0x6df
    "8b442450"                 # 074f  mov eax, dword ptr [rsp + 0x50]
    "410fb74cc004"             # 0753  movzx ecx, word ptr [r8 + rax*8 + 4]
    "66418954c004"             # 0759  mov word ptr [r8 + rax*8 + 4], dx
    "4439c8"                   # 075f  cmp eax, r9d
    "740a"                     # 0762  je 0x76e
    "89ca"                     # 0764  mov edx, ecx
    "410fb644c006"             # 0766  movzx eax, byte ptr [r8 + rax*8 + 6]
    "ebe5"                     # 076c  jmp 0x753
    "8b442444"                 # 076e  mov eax, dword ptr [rsp + 0x44]
    "ffc0"                     # 0772  inc eax
    "e9eefeffff"               # 0774  jmp 0x667
    "31c0"                     # 0779  xor eax, eax
    "eb05"                     # 077b  jmp 0x782
    "b801000000"               # 077d  mov eax, 1
    "4881c4e8000000"           # 0782  add rsp, 0xe8
    "c3"                       # 0789  ret
)

# When the PSU goes to the garage, restore the empty case efficiency on
# the remaining tree. FETCH saves the destination just before its plan.
EMPTY_EFFICIENCY = bytes.fromhex(
    "4883ec38"                 # 0790  sub rsp, 0x38
    "488991d8000000"           # 0794  mov qword ptr [rcx + 0xd8], rdx
    "4889542420"               # 079b  mov qword ptr [rsp + 0x20], rdx
    "488b4158"                 # 07a0  mov rax, qword ptr [rcx + 0x58]
    "488b4960"                 # 07a4  mov rcx, qword ptr [rcx + 0x60]
    "48894c2428"               # 07a8  mov qword ptr [rsp + 0x28], rcx
    "483b442428"               # 07ad  cmp rax, qword ptr [rsp + 0x28]
    "731d"                     # 07b2  jae 0x7d1
    "488b08"                   # 07b4  mov rcx, qword ptr [rax]
    "4883c008"                 # 07b7  add rax, 8
    "4889442430"               # 07bb  mov qword ptr [rsp + 0x30], rax
    "488b542420"               # 07c0  mov rdx, qword ptr [rsp + 0x20]
    "e8c6ffffff"               # 07c5  call 0x790
    "488b442430"               # 07ca  mov rax, qword ptr [rsp + 0x30]
    "ebdc"                     # 07cf  jmp 0x7ad
    "4883c438"                 # 07d1  add rsp, 0x38
    "c3"                       # 07d5  ret
)

# After acquisition and job removal, compact the owned child vector and
# plan together. Detach overflow before invoking the game inventory routines.
# Reset mining only for returned parts and include them in Recent items.
DETACH = bytes.fromhex(
    "4881ec48040000"           # 0800  sub rsp, 0x448
    "488b4228"                 # 0807  mov rax, qword ptr [rdx + 0x28]
    "83b83002000006"           # 080b  cmp dword ptr [rax + 0x230], 6
    "741a"                     # 0812  je 0x82e
    "83b83002000005"           # 0814  cmp dword ptr [rax + 0x230], 5
    "0f85e6000000"             # 081b  jne 0x907
    "83b83402000004"           # 0821  cmp dword ptr [rax + 0x234], 4
    "0f85d9000000"             # 0828  jne 0x907
    "4881c1f8070000"           # 082e  add rcx, 0x7f8
    "48894c2420"               # 0835  mov qword ptr [rsp + 0x20], rcx
    "488b4258"                 # 083a  mov rax, qword ptr [rdx + 0x58]
    "31c9"                     # 083e  xor ecx, ecx
    "4531c9"                   # 0840  xor r9d, r9d
    "4531d2"                   # 0843  xor r10d, r10d
    "894c2434"                 # 0846  mov dword ptr [rsp + 0x34], ecx
    "4c8d1cc8"                 # 084a  lea r11, [rax + rcx*8]
    "4c3b5a60"                 # 084e  cmp r11, qword ptr [rdx + 0x60]
    "7354"                     # 0852  jae 0x8a8
    "4d8b1b"                   # 0854  mov r11, qword ptr [r11]
    "4d8b5b28"                 # 0857  mov r11, qword ptr [r11 + 0x28]
    "4183bb300200000b"         # 085b  cmp dword ptr [r11 + 0x230], 0xb
    "7519"                     # 0863  jne 0x87e
    "6641837cc804ff"           # 0865  cmp word ptr [r8 + rcx*8 + 4], -1
    "410f94c3"                 # 086c  sete r11b
    "44085c2434"               # 0870  or byte ptr [rsp + 0x34], r11b
    "4180f301"                 # 0875  xor r11b, 1
    "44085c2435"               # 0879  or byte ptr [rsp + 0x35], r11b
    "4c8b1cc8"                 # 087e  mov r11, qword ptr [rax + rcx*8]
    "6641837cc804ff"           # 0882  cmp word ptr [r8 + rcx*8 + 4], -1
    "7411"                     # 0889  je 0x89c
    "4e891cc8"                 # 088b  mov qword ptr [rax + r9*8], r11
    "4d8b1cc8"                 # 088f  mov r11, qword ptr [r8 + rcx*8]
    "4f891cc8"                 # 0893  mov qword ptr [r8 + r9*8], r11
    "41ffc1"                   # 0897  inc r9d
    "eb08"                     # 089a  jmp 0x8a4
    "4e895cd440"               # 089c  mov qword ptr [rsp + r10*8 + 0x40], r11
    "41ffc2"                   # 08a1  inc r10d
    "ffc1"                     # 08a4  inc ecx
    "eba2"                     # 08a6  jmp 0x84a
    "4a8d04c8"                 # 08a8  lea rax, [rax + r9*8]
    "48894260"                 # 08ac  mov qword ptr [rdx + 0x60], rax
    "4489542428"               # 08b0  mov dword ptr [rsp + 0x28], r10d
    "66837c243401"             # 08b5  cmp word ptr [rsp + 0x34], 1
    "7513"                     # 08bb  jne 0x8d0
    "4889d1"                   # 08bd  mov rcx, rdx
    "498b50f8"                 # 08c0  mov rdx, qword ptr [r8 - 8]
    "488b92d8000000"           # 08c4  mov rdx, qword ptr [rdx + 0xd8]
    "e8c0feffff"               # 08cb  call 0x790
    "31c0"                     # 08d0  xor eax, eax
    "3b442428"                 # 08d2  cmp eax, dword ptr [rsp + 0x28]
    "732f"                     # 08d6  jae 0x907
    "89442430"                 # 08d8  mov dword ptr [rsp + 0x30], eax
    "488b4cc440"               # 08dc  mov rcx, qword ptr [rsp + rax*8 + 0x40]
    "e89a0f1a00"               # 08e1  call 0x1a1880
    "8b442430"                 # 08e6  mov eax, dword ptr [rsp + 0x30]
    "488b54c440"               # 08ea  mov rdx, qword ptr [rsp + rax*8 + 0x40]
    "488b4c2420"               # 08ef  mov rcx, qword ptr [rsp + 0x20]
    "41b801000000"             # 08f4  mov r8d, 1
    "e8f1130f00"               # 08fa  call 0xf1cf0
    "8b442430"                 # 08ff  mov eax, dword ptr [rsp + 0x30]
    "ffc0"                     # 0903  inc eax
    "ebcb"                     # 0905  jmp 0x8d2
    "4881c448040000"           # 0907  add rsp, 0x448
    "c3"                       # 090e  ret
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
    (0x600, BOARD_PLAN, 0xe8),
    (0x790, EMPTY_EFFICIENCY, 0x38),
    (0x800, DETACH, 0x448),
)
EXTERNAL_REL32 = (
    0xe6, 0x242, 0x303, 0x322, 0x46a, 0x496, 0x4a3, 0x4c6,
    0x4d3, 0x4e1, 0x50b, 0x525, 0x532, 0x53a, 0x545, 0x6fa,
    0x8e2, 0x8fb,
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

# 0.1.5 required every child to fit. Only PLAN and FETCH differ from
# the common routines. Keep the previous machine code for additive updates.
PLAN_015 = bytes.fromhex(
    "4883ec784c894424204c89442428488b415848894424304c8b49604c894c24384929c14981f90004"
    "00000f87dd0100004885d20f84d4010000488b4258483b42600f85c6010000488b52284885d20f84"
    "b9010000488b49288b82300200003b81300200000f85a301000083f806741683f8050f8595010000"
    "83ba34020000040f8588010000488b82a00100004889442440488b92a80100004889542448488b44"
    "2430483b4424380f8459010000488b004885c00f8454010000488b48284885c90f84470100004889"
    "4c245031c089442460488b542440483b5424480f832c0100004889542458488b4c2450e8d07d1600"
    "488b54245884c00f84cf000000448b420c448b4a10833a0a751366837a3802740c488b442450448b"
    "00448b48044585c00f8ee70000004585c90f8ede0000004181f8ff0000000f87d10000004181f900"
    "0200000f87c40000004531db438d040b3b42107f774531d2438d04023b420c7f65488b4c2420483b"
    "4c2428746f0fb741043b4424607549833a0a755066837a380274490fb7010fb6510601c24139d27d"
    "2a438d140239c27e220fb741020fb6510701c24139d37d13438d140b39c27e0b488b5424584183c2"
    "0aeb9d488b5424584883c108eba04183c30aeb804881c288000000ff442460e9fafeffff66448911"
    "66448959028b442460668941044488410644884907488344242808488344243008e997feffffb801"
    "000000eb0231c04883c478c3"
)
FETCH_015 = bytes.fromhex(
    "4881ec4804000048894c242048895424284c89442430488b422883b83002000006741283b8300200"
    "0005753683b83402000004752d488b91e8060000488b4c24284c8d442440e815fdffff84c00f840d"
    "010000488b4c2420488b5424284c8b442430e8b9cf00004885c00f84f00000004889442438488b54"
    "2428498d8d20010000e89a4d1900488b442438488b542428488b4a2883b93002000006741a83b930"
    "020000050f85b800000083b934020000040f85ab0000004c8b42584c3b42600f849d0000000fb74a"
    "5666894856488b4828488b89a00100004c8d4c24404d8b10450fb759046645895a544d69db880000"
    "004901cb410fb711410353046641895250410fb75102410353086641895252488b5424284983c108"
    "4983c0084c3b426072bb0f1042580f1048580f114a580f114058488b48684c8b42684c8940684889"
    "4a68488b8ad80000004c8b80d8000000488988d80000004c8982d8000000eb0231c04881c4480400"
    "00c3"
)
ROUTINES_015 = (
    (0x0, PLAN_015, 0x78),
    (0x230, MATCH, 0x448),
    (0x2a0, FETCH_015, 0x448),
    (0x420, PRICE, 0x158),
    (0x480, EMPTY, 0x0),
    (0x4b0, STOCK, 0x0),
    (0x500, ROOT, 0x0),
    (0x540, COUNT, 0x0),
)
EXTERNAL_REL32_015 = (
    0xec, 0x242, 0x303, 0x322, 0x46a, 0x496, 0x4a3, 0x4c6,
    0x4d3, 0x4e1, 0x50b, 0x525, 0x532, 0x53a, 0x545,
)

RESULTS_015 = {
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
# 0.1.6 returned excess motherboard parts only. Preserve those rules
# when the user installs an unrelated feature on an existing 0.1.6 build.
PLAN_016 = bytes.fromhex(
    "4883ec784c894424204c89442428488b415848894424304c8b49604c894c24384929c14981f90004"
    "00000f87e10100004885d20f84d8010000488b4258483b42600f85ca010000488b52284885d20f84"
    "bd010000488b49288b82300200003b81300200000f85a701000083f8060f84a501000083f8050f85"
    "9501000083ba34020000040f8588010000488b82a00100004889442440488b92a801000048895424"
    "48488b442430483b4424380f8459010000488b004885c00f8454010000488b48284885c90f844701"
    "000048894c245031c089442460488b542440483b5424480f832c0100004889542458488b4c2450e8"
    "cc7d1600488b54245884c00f84cf000000448b420c448b4a10833a0a751366837a3802740c488b44"
    "2450448b00448b48044585c00f8ee70000004585c90f8ede0000004181f8ff0000000f87d1000000"
    "4181f9000200000f87c40000004531db438d040b3b42107f774531d2438d04023b420c7f65488b4c"
    "2420483b4c2428746f0fb741043b4424607549833a0a755066837a380274490fb7010fb6510601c2"
    "4139d27d2a438d140239c27e220fb741020fb6510701c24139d37d13438d140b39c27e0b488b5424"
    "584183c20aeb9d488b5424584883c108eba04183c30aeb804881c288000000ff442460e9fafeffff"
    "6644891166448959028b442460668941044488410644884907488344242808488344243008e997fe"
    "ffffb801000000eb0231c04883c478c3488b4c24304c8b4c2438e8d9030000ebea"
)
DETACH_016 = bytes.fromhex(
    "4881ec48040000488b422883b830020000060f858f0000004881c1f807000048894c2420488b4258"
    "31c94531c94531d24c8d1cc84c3b5a6073294d8b1b6641837cc804ff74114e891cc84d8b1cc84f89"
    "1cc841ffc1eb084e895cd44041ffc2ffc1ebcd4a8d04c848894260448954242831c03b442428732f"
    "89442430488b4cc440e8fa0f1a008b442430488b54c440488b4c242041b801000000e851140f008b"
    "442430ffc0ebcb4881c448040000c3"
)
ROUTINES_016 = (
    (0x0, PLAN_016, 0x78),
    (0x230, MATCH, 0x448),
    (0x2a0, FETCH, 0x448),
    (0x420, PRICE, 0x158),
    (0x480, EMPTY, 0x0),
    (0x4b0, STOCK, 0x0),
    (0x500, ROOT, 0x0),
    (0x540, COUNT, 0x0),
    (0x600, BOARD_PLAN, 0xe8),
    (0x800, DETACH_016, 0x448),
)
EXTERNAL_REL32_016 = (
    0xf0, 0x242, 0x303, 0x322, 0x46a, 0x496, 0x4a3, 0x4c6,
    0x4d3, 0x4e1, 0x50b, 0x525, 0x532, 0x53a, 0x545, 0x6fa,
    0x882, 0x89b,
)
RESULTS_016 = {
    "v013": ("6a6e970efe13d5f60bab931098d725fcaa0e71da2333e32d77ad0a96eea2f50f", 0x442166),
    "garage-power": ("d91c448934201819de9a597c01113a7889b854c9dff466c87fb66d4674b9be37", 0x4340cc),
    "v4-power": ("0f97dff9d2f316ec15974b2c096d1eed7732c6e4b89879a9713e83b98d886a1d", 0x442afe),
    "all-v5-power": ("dee4c9fa162a0f7745f29e6e66734fff159d10892b640d4341281e67602804d0", 0x439f00),
    "garage-v5-power": ("e0f4eded1005d061ce921357bf3c8be33389f1f9099547e3f3a4c109c83c5c18", 0x43be65),
    "power": ("bfad698ca87c84af95846cb5a18faff5fa6073b03241f75a2c8f8ff318461768", 0x43f850),
    "text-power": ("f394ed8d769c2b90f080706032587ce183676b70c534ee7eb068c38779732992", 0x43d8eb),
    "original": ("30412499763eb2ce0a058466d7bc4e29c6ef37ebdd1823fa1d5d8abde6e4c9fd", 0x4370cc),
    "text": ("c2f17fe8fdd84bb8528310ba87cb1a91e932f3b714967519071f7cdb801ffa28", 0x43eb4b),
    "v4": ("623de1eea64d29bee7c38d418f4a66dc33454b991d8b2332f36e817635cb1120", 0x437207),
    "garage-v5": ("5fb07fc16b79f305c7a575dbc16fa3ab249ff3f1591d80ed213bd0e6f4de9e44", 0x44068d),
    "all-v5": ("7ff95de0575fa42eda9480bf6714b881b3c630fcca6678273b18520b50c705cc", 0x43e728),
    "garage": ("4a2dc4eb92fa504f2341ea4317c710fec57231020ba2c16f3aa582c1b8af333c", 0x438b54),
    "ui": ("ef83888a7db98496711d96351da880f0bee3f6901698384136defcb98e893aa8", 0x436bef),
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


def add(data, checksum, *, revision=17):
    """Append an RX section after the existing features and extend x64 unwind data."""
    buf = bytearray(data)
    count = struct.unpack_from("<H", buf, 0x13e)[0]
    header = 0x240 + 40 * count
    if header + 40 > 0x400 or any(buf[header:header + 40]):
        raise ValueError("No free section header")
    rva = _u32(buf, 0x188)
    routines, relocations, calls, unwind, size = {
        14: (OLD_ROUTINES, OLD_EXTERNAL_REL32, OLD_CALLS, 0x540, 0x600),
        15: (ROUTINES_015, EXTERNAL_REL32_015, CALLS, 0x560, 0x600),
        16: (ROUTINES_016, EXTERNAL_REL32_016, CALLS, 0x560, 0x900),
        17: (ROUTINES, EXTERNAL_REL32, CALLS, 0x560, 0x940),
    }[revision]
    code = bytearray(size)
    # .pdata has insufficient padding. Keep all entries sorted in a new
    # directory, leaving the previous directory intact for later upgrades.
    entries = buf[0x3fee00:0x3fee00 + _u32(buf, 0x1dc)]
    for start, body, frame in routines:
        code[start:start + len(body)] = body
        if frame:
            if frame <= 128:
                record = bytes([1, 4, 1, 0, 4, ((frame // 8 - 1) << 4) | 2, 0, 0])
            else:
                record = struct.pack("<6BH", 1, 7, 2, 0, 7, 1, frame // 8)
            code[unwind:unwind + 8] = record
            entries.extend(struct.pack("<III", rva + start, rva + start + len(body), rva + unwind))
            unwind += 8
    for pos in relocations:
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
    _redirect(buf, rva, calls)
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
    "v013": ("008d1bfa2fcb24d9f7e8045cad7671ec1c9df897c1221ce75e00595b53c71862", 0x434b78),
    "garage-power": ("98fbf3d4a1250db7c0ce077215957b84731ade266f49c30d1f48698ef32246e0", 0x436add),
    "v4-power": ("ccc299a9ec28167cfce6f33a5005a9dd0193bee5e845f913ae8170c1339728ea", 0x435510),
    "all-v5-power": ("d5bf06f45897b49b48f18d3bcb5fb1830d6300e9e34551691eec3adea6047f12", 0x43c911),
    "garage-v5-power": ("43b98afc77c9b0fe2619a089993275c951b73b1fe8ae0aae8e51108a4b65f44b", 0x43e876),
    "power": ("cf2bfacc0c884361f0b7ac5dda5c12f80c1938d90c46830503455b6879dd15b4", 0x443230),
    "text-power": ("764001d2dff1668dc200e7d2eb7c95e533ebc4545aa9f69d0db093c1c4557699", 0x4412cb),
    "original": ("848c3982c6c5f6cb05566b73631f65db48b287964f1f433fe28ebf239c276afe", 0x437aac),
    "text": ("87129eb7ce86329cf764874bffe4c1fdb68c05be1b14aad5af6c6d52aae826f3", 0x44252b),
    "v4": ("04d3200b6924ccfc781aad3e3d3c2f02c812c1aa561d3b7d27419a51bba0920c", 0x439c18),
    "garage-v5": ("0df495cca5a9222e43c058819170df106b226bddce746a9275d87aa9b9b1959f", 0x44309e),
    "all-v5": ("f347bc2ae7d127f3a50299d784a5f68256b8208c3f8900d3889b735ff9c7c2ac", 0x441139),
    "garage": ("1dcc04299e266477fe03acc8e72312420ac93f66ccee1d059548657bc5251f86", 0x43b565),
    "ui": ("3c98ba170fb7d9cd5a164bd01254883c98caa9ffd63abb32612e668e5dbddc93", 0x439600),
}
