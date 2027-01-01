# Native routines for 5.3.1

The [patcher](../patcher.py) uses the compiled [SD and HD modules](../cmts/payloads/). Building the Windows patcher requires no C compiler.

## Verify the native modules

From the repository root, use PowerShell, LLVM 23.1.7 for Win64 and Python with `pefile`. The [verification script](verify.ps1) builds both variants of [controls.c](controls.c) and the [renderer](render.c) under `build/native/`. It compares them to the checked-in code without rewriting it. Pass `-LlvmBin` or `-Python` to select other tool locations.

```powershell
python -m pip install pefile
.\native\verify.ps1
```

To update a module after reviewing a source change, run the corresponding command below. Keep the exact DLL names because the linker includes them in the compiled data. Add `--check` to compare without writing.

```powershell
python native/pack.py build/native/plan-sd.dll
python native/pack.py build/native/plan-hd.dll --hd
python native/pack_render.py build/native/render.dll
git diff -- cmts/payloads
```

The DLL is a temporary build artifact. The packer extracts position-independent code, read-only data and unwind records. It rejects imports and base relocations. Three leaf adapters pass the SDL event pointer to the handlers for world shortcuts, input mapping and key release. The game checks world shortcuts first. Skipping only the input mapping still lets quick save, dust view and founder relocation fire. Both stages check the current bindings and flags on each press, including auto-repeat.

A fourth adapter passes the keyboard menu event from R14. The extension adds a submenu before the native Back item, using the existing menu map and capture prompt. Both drawing and pointer handling use the same vertical offset. The four-byte preferences header remains compatible with 0.1.8 and 0.1.9. Six additional SDL scancodes store pick, rotate, up, left, down and right. An incomplete or invalid list falls back to the defaults without changing valid enable flags.

Three calls to the selection handler route mouse, keyboard and gamepad activation of Restore defaults to the same function. It clears pending actions and held directions, refreshes all six labels and writes the existing preferences format. Other rows use the original handler.

The installer keeps old payloads from 0.1.8 onward in the [legacy modules](../cmts/payloads/legacy/) so that updating an unrelated feature can preserve an existing installation. In the 0.1.18 release, selecting `tools` or `all` installs SD. Its settings routine omits both drawing and input handling for the graphics row. It keeps animation settings and preserves the HD preference bits for rollback.

The installer adds one read-only executable section and uses the zero-filled end of the existing data page for preferences and input state. The original exception directory and checksum are retained for later upgrades. Changing the compiled code also requires separately verifying each supported input, recalculating its PE checksum and updating the expected output hashes. The packer intentionally leaves the verification catalogue intact.

## Gameplay tools in 0.1.12

[clipboard.h](placement/clipboard.h) stores a preorder list of equipment definitions with parent indices and exclusive subtree ends. Before placement it reserves each garage object once, checks the quote and calls the game's placement validator. The cursor adapter restores the original cell immediately after each draw call. Loading a save or starting a scenario clears the selection.

[gameplay.h](gameplay.h) handles repeat placement, research timing, hiring and trading. Research sums the rates returned by the native task estimator. Market quantity limits in [tools.py](../cmts/tools.py) use a separate constant restricted to trading sites. Do not edit the shared floating-point constant used by automatic payments. The bulk replacement row also changes with this module.

The result screen bypasses the ordinary settings renderer. Its button bounds are recorded during rendering and used for click dispatch in [controls.c](controls.c). Test the four actions with the ordinary settings page both active and inactive.

## Area rotation in 0.1.13

During paste preview, the existing Rotate binding transforms each root footprint from (x, y) to (y, area width в€’ x в€’ current item width) and exchanges the selection dimensions. Child slots remain in local coordinates. Placement checks use the resulting facing. On confirmation, the native rotation routine at RVA `0x44560` turns the held assembly before placement, with model cycling disabled. Preview never modifies garage items or the source equipment.

When rebuilding a 0.1.12 installation, trade references must target the limit at the end of the selected version's payload. Using the current payload length would change older files even when updating an unrelated feature.

## Purchase limits and placement in 0.1.14

The buy panel, Maximum and both quantity-wheel paths use the same limit in [gameplay.h](gameplay.h). The buy form snapshots the position limit when it opens. Subtract holdings and cap by funds after fees and the transaction ceiling. The buy wheel uses the price tier to select its step.

Placement uses the original garage lookup before comparing stored wear in [clipboard.h](placement/clipboard.h). Comparing the full child tree prevents substitution of a different PC configuration. The clipboard additionally skips units reserved by earlier plan entries. No wear values are written.

## Exact selection and sale steps in 0.1.15

The game stores the hovered object's rectangle at world offset `0xd78`. For multi-cell equipment, drawFacilityBackground also stores the exact column and row at `0xecc` and `0xec8`. Use the latter pair only inside the current rectangle because empty tiles can retain old coordinates. Both corners, cursor drawing and dimensions use the same hit calculation.

The sell wheel uses the selected coin's holdings at offset `0x88`. Both trading directions snap to full steps. The sell Maximum button still uses the game handler.

## Equipment preview in 0.1.16

[preview.h](placement/preview.h) draws a translucent copy just before the selection corners. The adapter at RVA `0x76176` passes the facility camera in R12 to `drawPreview`. It keeps the original visibility test and return value. The preview uses the same pointed cell as placement.

`buildPreview` constructs temporary objects from the clipboard definitions and slot positions. It rotates these objects with the game's held-item routine, then sorts the roots back to front. A new selection or rotation invalidates this cached view. Moving the pointer only changes projection. The draw path uses alpha 148/255, excludes the preview from hit testing and restores the camera crop pointer. Placement validation, inventory reservations and purchases remain in the confirmation path.

## HD graphics and placement in 0.1.17

The HD upgrade path reuses the 0.1.17 renderer. Compile controls with `-DCMTS_HD` for the HD preferences menu. The SD source archive omits the HD atlases.

[renderer.py](../cmts/renderer.py) links the renderer and its unwind records into the tools section. [dual.h](graphics/dual.h) keeps the native SD handles and chooses an HD partner using the sprite groups in [groups.h](graphics/groups.h). [graphics.h](graphics/graphics.h) draws the quality selector. The last six bytes of the 16-byte record in [profile.h](profile.h) store two animation options, a format marker and a 12-bit SD mask. Older records default to HD.

[relocate.h](placement/relocate.h) handles moves and [popup.h](placement/popup.h) prompts for blocked placements. [walls.h](placement/walls.h) handles dragging and costs. To check a full build, run the tests with `CMTS_ORIGINAL` set to an unmodified 5.3.1 EXE. The three texture checksums are in [textures.py](../cmts/textures.py).

## Planner import in 0.1.19-dev

[planner.h](placement/planner.h) reads CF_UNICODETEXT on a paste request. The clipboard sequence number keeps an internal copy or rotated preview ahead of an unchanged system plan. Ctrl+Shift+V forces a fresh import. A pending cut takes priority until placed or cancelled.

The standalone planner writes `CMTS-PLAN/1:WWWHHH:cells:checksum` with three decimal digits per dimension (1–100). Cells are in native row-major order. A dot leaves a tile untouched, 0–3 encode a cabinet origin and turn, a dash marks its second tile, and 4 places AC. The last field is the lowercase eight-digit FNV-1a checksum of the ASCII prefix through the final cell. It detects transcription errors. The reader also checks length, bounds and unique ownership of every second tile. No IDs, executable commands, prices or pointers are accepted from the clipboard.

Ctrl+Alt+V rereads the system clipboard and skips template selection. Enter or keypad Enter at the template prompt uses the pending layout without reading the clipboard again. Empty cabinets and AC units are leaf entries. Each cabinet takes its orientation from the plan and has no child slots to reserve. The usual assembly check excludes populated cabinets and the normal placement path handles shop purchases. The same shortcuts work over the garage and the floor.

When copying contents, the sample must be a top-level 45U cabinet in the room or garage. The storage handler at the call site `0x25778` receives input while the garage has focus, even with no active floor tile. During selection it verifies the hovered pointer against the garage inventory before reading the item. Ordinary pickup, tab navigation and the close button use the original handler. Both selection paths share the snapshot and reservation logic. Each root stores the turn delta from that sample. Preview, validation and placement add the same delta to the area rotation. Child slots are copied in the sample's original orientation. The regular placement routine handles costs, conflicts and rotation of attachments.

For the HD payload, compile the same file with `-DCMTS_HD` and compare the output of `native.pack.pack` against [controls_hd.py](../cmts/payloads/controls_hd.py). The HD branch reuses the 0.1.17 renderer. Legacy 0.1.18 SD builds are recognized via `legacy0118.py`. The initial 0.1.19-dev import builds are retained in `legacy_plan_sd.py` and `legacy_plan_hd.py` for upgrades. Run `node tests/test_planner.cjs` for the standalone exporter and `python -m unittest discover -s tests` with Unicorn installed for native clipboard tests.

## Room-wide cabinet filling in 0.1.19-dev.5

[fill.h](placement/fill.h) handles Ctrl+F through the facility and modal input hooks. It lists distinct ASIC and FPGA definitions from the shop and loose garage inventory. The Empty, Partial and All tabs filter top-level `rack2x1x45U` items in the selected facility by whether they already have children.

A detached cabinet references the original contents for read-only geometry checks. Each candidate slot passes the game's slot finder and a separate bounds and overlap check. The shelf check can also succeed on an existing shelf, so the planner checks its height before adding one. Only shelves with a confirmed device above them enter the order. Consecutive cabinets with identical geometry reuse the slot calculation. Odd quarter turns swap local X and Y. Placement uses the game's inventory and installation calls for additions only.

The preview and confirmation repeat the inventory and price checks. A change in model, target cabinets, turns, planned slots, stock counts or total requires review. A max heap preserves wear priority. Scratch storage is independent of the area clipboard. The previous dev.4 SD and HD payloads are kept in `legacy_fill_sd.py` and `legacy_fill_hd.py` for upgrades.
