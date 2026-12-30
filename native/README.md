# Native routines for 5.3.1

The patcher ships with compiled routines in `tools531.py` and `render_payload.py`. Building the patcher itself requires no C compiler. To reproduce the native code with LLVM 23.1.7 for Win64 and Python with `pefile`, run these commands from the repository root in a scratch checkout.

```powershell
clang.exe --target=x86_64-pc-windows-msvc -fno-jump-tables -Wall -Werror -O2 -ffreestanding -fno-stack-protector -funwind-tables -fno-builtin -c native/controls.c -o controls.obj
lld-link.exe /dll /noentry /nodefaultlib /out:controls.dll /timestamp:0 /base:0x180000000 controls.obj
python native/pack.py controls.dll
clang.exe --target=x86_64-pc-windows-msvc -fno-jump-tables -Wall -Werror -O2 -ffreestanding -fno-stack-protector -funwind-tables -fno-builtin -c native/render.c -o render.obj
lld-link.exe /dll /noentry /nodefaultlib /out:render.dll /timestamp:0 /base:0x180000000 render.obj
python native/pack_render.py render.dll
git diff -- tools531.py render_payload.py
```

The DLL is a temporary build artifact. The packer extracts position-independent code, read-only data and unwind records. It rejects imports and base relocations. Three leaf adapters pass the SDL event pointer to the handlers for world shortcuts, input mapping and key release. The game checks world shortcuts first. Skipping only the input mapping still lets quick save, dust view and founder relocation fire. Both stages check the current bindings and flags on each press, including auto-repeat.

A fourth adapter passes the keyboard menu event from R14. The extension adds a submenu before the native Back item, using the existing menu map and capture prompt. Both drawing and pointer handling use the same vertical offset. The four-byte preferences header remains compatible with 0.1.8 and 0.1.9. Six additional SDL scancodes store pick, rotate, up, left, down and right. An incomplete or invalid list falls back to the defaults without changing valid enable flags.

Three calls to the selection handler route mouse, keyboard and gamepad activation of Restore defaults to the same function. It clears pending actions and held directions, refreshes all six labels and writes the existing preferences format. Other rows use the original handler.

The installer keeps the 0.1.8, 0.1.9, 0.1.10, 0.1.11, 0.1.12, 0.1.13, 0.1.14 0.1.15 and 0.1.16 payloads in `legacy018.py`, `legacy019.py`, `legacy0110.py`, `legacy0111.py`, `legacy0112.py`, `legacy0113.py`, `legacy0114.py` `legacy0115.py` and `legacy0116.py` so an unrelated patch can preserve an older controls installation. Selecting `tools` or `all` upgrades the controls to 0.1.17.

The installer adds one read-only executable section and uses the zero-filled end of the existing data page for preferences and input state. The original exception directory and checksum are retained for later upgrades. Changing the compiled code also requires separately verifying each supported input, recalculating its PE checksum and updating the expected output hashes. The packer intentionally leaves the verification catalogue intact.

## Gameplay tools in 0.1.12

[clipboard.h](clipboard.h) stores a preorder list of equipment definitions with parent indices and exclusive subtree ends. Before placement it reserves each garage object once, checks the quote and calls the game's placement validator. The cursor adapter restores the original cell immediately after each draw call. Loading a save or starting a scenario clears the selection.

[gameplay.h](gameplay.h) handles repeat placement, research timing, hiring and trading. Research sums the rates returned by the native task estimator. Market quantity limits in [tools531.py](../tools531.py) use a separate constant restricted to trading sites. Do not edit the shared floating-point constant used by automatic payments. The bulk replacement row also changes with this module.

The result screen bypasses the ordinary settings renderer. Its button bounds are recorded during rendering and used for click dispatch in [controls.c](controls.c). Test the four actions with the ordinary settings page both active and inactive.

## Area rotation in 0.1.13

During paste preview, the existing Rotate binding transforms each root footprint from (x, y) to (y, area width в€’ x в€’ current item width) and exchanges the selection dimensions. Child slots remain in local coordinates. Placement checks use the resulting facing. On confirmation, the native rotation routine at RVA `0x44560` turns the held assembly before placement, with model cycling disabled. Preview never modifies garage items or the source equipment.

When rebuilding a 0.1.12 installation, trade references must target the limit at the end of the selected version's payload. Using the current payload length would change older files even when updating an unrelated feature.

## Purchase limits and placement in 0.1.14

The buy panel, Maximum and both quantity-wheel paths use the same limit in [gameplay.h](gameplay.h). The buy form snapshots the position limit when it opens. Subtract holdings and cap by funds after fees and the transaction ceiling. The buy wheel uses the price tier to select its step.

Placement uses the original garage lookup before comparing stored wear in [clipboard.h](clipboard.h). Comparing the full child tree prevents substitution of a different PC configuration. The clipboard additionally skips units reserved by earlier plan entries. No wear values are written.

## Exact selection and sale steps in 0.1.15

The game stores the hovered object's rectangle at world offset `0xd78`. For multi-cell equipment, drawFacilityBackground also stores the exact column and row at `0xecc` and `0xec8`. Use the latter pair only inside the current rectangle because empty tiles can retain old coordinates. Both corners, cursor drawing and dimensions use the same hit calculation.

The sell wheel uses the selected coin's holdings at offset `0x88`. Both trading directions snap to full steps. The sell Maximum button still uses the game handler.

## Equipment preview in 0.1.16

[preview.h](preview.h) draws a translucent copy just before the selection corners. The adapter at RVA `0x76176` passes the facility camera in R12 to `drawPreview`. It keeps the original visibility test and return value. The preview uses the same pointed cell as placement.

`buildPreview` constructs temporary objects from the clipboard definitions and slot positions. It rotates these objects with the game's held-item routine, then sorts the roots back to front. A new selection or rotation invalidates this cached view. Moving the pointer only changes projection. The draw path uses alpha 148/255, excludes the preview from hit testing and restores the camera crop pointer. Placement validation, inventory reservations and purchases remain in the confirmation path.

## HD graphics and placement in 0.1.17

[render531.py](../render531.py) links the renderer and its unwind records into the tools section. [dual.h](dual.h) keeps the native SD handles and chooses an HD partner using the sprite groups in [groups.h](groups.h). [graphics.h](graphics.h) draws the quality selector. The last six bytes of the 16-byte record in [profile.h](profile.h) store two animation options, a format marker and a 12-bit SD mask. Older records default to HD.

[relocate.h](relocate.h) handles moves and [popup.h](popup.h) prompts for blocked placements. [walls.h](walls.h) handles dragging and costs. To check a full build, run the tests with `CMTS_ORIGINAL` set to an unmodified 5.3.1 EXE. The three texture checksums are in [textures.py](../textures.py).
