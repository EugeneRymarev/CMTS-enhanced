# Native routines for 5.3.1

The patcher ships with compiled routines in `tools531.py`. Building the patcher itself requires no C compiler. To reproduce the native code with LLVM 23.1.7 for Win64 and Python with `pefile`, run these commands from the repository root in a scratch checkout.

```powershell
clang.exe --target=x86_64-pc-windows-msvc -Wall -Werror -O2 -ffreestanding -fno-stack-protector -funwind-tables -fno-builtin -c native/controls.c -o controls.obj
lld-link.exe /dll /noentry /nodefaultlib /out:controls.dll /timestamp:0 /base:0x180000000 controls.obj
python native/pack.py controls.dll
git diff -- tools531.py
```

The DLL is a temporary build artifact. The packer extracts position-independent code, read-only data and unwind records. It rejects imports and base relocations. The two leaf adapters supply the SDL event pointer held in a nonvolatile register at each key call site.

The installer adds one read-only executable section and uses the zero-filled end of the existing data page for preferences and input state. The original exception directory and checksum are retained for later upgrades. Changing the compiled code also requires separately verifying each supported input, recalculating its PE checksum and updating the expected output hashes. The packer intentionally leaves the verification catalogue intact.
