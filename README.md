# CMTS-enhanced

**English** · [Русский](README.ru.md) · [Project on GitHub](https://github.com/EugeneRymarev/CMTS-enhanced)

**0.1.20 · Windows x64** · [Download HD](https://github.com/EugeneRymarev/CMTS-enhanced/releases/download/v0.1.20/CMTS-enhanced-HD.exe) · [Download SD](https://github.com/EugeneRymarev/CMTS-enhanced/releases/download/v0.1.20/CMTS-enhanced-SD.exe) · [Release notes and SHA-256](https://github.com/EugeneRymarev/CMTS-enhanced/releases/tag/v0.1.20)

An unofficial patcher for **Crypto Miner Tycoon Simulator 5.3.1, Windows x64**. Choose text layout fixes, garage stacks, FPGA/ASIC power buttons and bulk case and motherboard transfers as well as keyboard controls, staff transfers, area copying, research estimates, hiring filters and market tools. The patcher backs up and updates `game.exe`. Launch the game with the usual Play button in Steam.

## Paste from the [rack planner](docs/CMTS-Layouts.html)

In either edition of 0.1.20, select **1** or use `--patch tools`. Hover over a room in the right sidebar to get its dimensions for the planner. The tooltip shows the plot width and height in tiles alongside the total area, for example **XMR (2116 tiles) · 46 × 46**.

1. Open the local `docs/CMTS-Layouts.html` file. Click **Copy plan** below a layout. For a single block, select it under “Block assembly” and click **Copy block**. If the browser highlights a code, press **Ctrl+C**.
2. With an empty cursor, choose how to fill the layout.
   - **Ctrl+Alt+V** previews empty 45U cabinets and AC units, even with an empty garage. If you already pressed **Ctrl+V**, press **Enter** at the template prompt. Filled cabinets in storage stay intact.
   - **Ctrl+V** lets you click a 45U cabinet **in the garage or in the room** to copy its contents. Selecting a template leaves it in the garage until placement. AC-only blocks go straight to preview.
3. Check the preview and estimated cost. Use **R** to rotate if enabled. Left-click to place, or right-click or press **Esc** to cancel. The game uses matching garage items and buys missing equipment on placement. Walls and floors stay unchanged.
4. **Ctrl+V** repeats the paste. **Ctrl+Shift+V** rereads the plan so you can choose another template. After an in-game copy, **Ctrl+V** uses your latest in-game selection.

The Windows clipboard contains only dimensions, cabinet and AC positions, and cabinet directions. Use smaller blocks for complex builds above the 65,536-item limit, including nested parts.

## Fill or top up 45U cabinets

**Fixed in 0.1.20.** The Fill button works even when there is no floor tile behind it. For ASIC BTC-01, the estimate now includes all five levels of an empty 45U cabinet. Each cabinet holds 10 devices and 4 shelves. Check the updated cost before confirming, especially when filling an entire room.

Both editions of 0.1.20 support manually placed cabinets and planner layouts.

1. Finish or cancel any area selection. With an empty cursor, hover over the floor of the room and press **Ctrl+F**.
2. Select **Empty** for cabinets with no devices or shelves, **Partial** for cabinets that already contain at least one item, or **All** for both. The dialog starts on Empty if any empty cabinets exist, otherwise on Partial.
3. Use **<** and **>** to choose an ASIC or FPGA model. Review the number of suitable cabinets, total devices and shelves to add, quantities from storage, purchases and total cost.
4. Click **Fill** to take matching loose items from the garage, starting with the most worn devices, and buy the shortfall. Staff mount the new devices. **Esc**, right-click or **Cancel** closes the dialog without spending anything.

For example, a ten-device cabinet with six ASICs and all four shelves has room for four compatible FPGAs. If two matching FPGAs are in storage, the game buys two more. The existing ASICs and shelves stay in place. Full cabinets and other rooms are skipped.

The game checks stock and funds before placing anything. If a missing part cannot be bought or funds are insufficient, the operation stays blocked. Review changes to the quote and confirm again. The limit per operation is 8,192 cabinets and 65,536 items including shelves.

## Published releases

**Choose your edition.** Both patchers support the same game build. Close the game and select **1** to install all features of your chosen edition.

| Edition | Graphics | Download |
| --- | --- | --- |
| **0.1.20 SD** | Original textures. No quality selector. | [9.52 MB](https://github.com/EugeneRymarev/CMTS-enhanced/releases/download/v0.1.20/CMTS-enhanced-SD.exe) |
| **0.1.20 HD** | HD ×4 with 12 independent switches. | [95.00 MB](https://github.com/EugeneRymarev/CMTS-enhanced/releases/download/v0.1.20/CMTS-enhanced-HD.exe) |

- **Large farms.** Zoom out two more steps. In the pause menu you can disable equipment animations permanently or only while zoomed out.
- **Moving equipment.** Press **Ctrl+X** on one corner and click the opposite corner. Rotate the preview with **R** if enabled. Left-click to move or right-click to cancel. If some items cannot fit, the game asks before sending them to the garage. **Ctrl+V** offers partial placement or replacement where possible. Reused, fully assembled garage racks keep the installation state of their contents.
- **Walls.** Hold **Alt** and drag the base of a wall with the left mouse button. Check the materials and cost before releasing. Right-click or press Esc to cancel. Allow time for construction.
- **Market and hiring.** The market always shows the available purchase quantity and marks wheel input. The update fixes a crash when filtering candidates by salary.

**Switching editions.** Run the desired edition and choose **1** or use `--patch tools`. Your backup stays in place. SD ignores files in `gfx/hd4x`. HD adds missing textures and preserves existing files. Options 2–5 keep the current graphics.

![Same room in SD on the left and HD on the right](docs/compare/sd-hd-41.png)

[All 54 before and after comparisons](#before-and-after) · [SD and HD](#sd-hd) · [Gameplay changes](#gameplay-17)

## Quick start

1. Close the game. Download either `CMTS-enhanced-HD.exe` or `CMTS-enhanced-SD.exe`. No Python installation is required.
2. Double-click the patcher from any folder. By default it looks for `game.exe` in `C:\Program Files (x86)\Steam\steamapps\common\Crypto Miner Tycoon Simulator`.
3. Check the displayed path, type an action number and press Enter. When the patcher reports “Verified”, launch the game in Steam.

**Another Steam library?** Drag the desired `game.exe` onto the patcher or pass a file or directory on the command line. Explicit paths always win. Otherwise the patcher checks the default Steam folder, then its own folder and the working directory. If all three miss, it asks for a path.

| Menu | Option | Changes on a clean build |
| --- | --- | --- |
| 1 | `--patch all` | All features including controls, staff transfers and gameplay tools |
| 2 | `--patch text` | Five UI layout fixes from v3 |
| 3 | `--patch garage` | Stack unworn items and show wear on individual items |
| 4 | `--patch power` | FPGA and ASIC power buttons in Software and mining |
| 5 | `--patch cases` | Keep components during bulk case or motherboard replacement |
| 6 | `--restore` | Restore the EXE when a backup exists |
| 7 | | Exit without writing |

**Upgrading from 0.1–0.1.19?** Close the game and choose **1** for all current features. To install or update the controls, staff transfers and gameplay tools, run `--patch tools`. This preserves your installed transfer rules and backup.

**Backup and rollback.** Before the first change, the patcher saves and verifies `game.exe.cmts.bak` alongside the EXE. It never overwrites that backup. If saving or verification fails, installation stops. To roll back, close the game, run the patcher again and select **6**. The backup stays in place. If you started from a modified EXE, restore returns you to that build.

**Upgrading from an earlier copy.** Standard Steam launches need no changes. If you previously set a custom launch option to run `game-ui.exe`, remove that override once and keep your other options. The patcher leaves Steam settings and the old copy untouched.

## Command line

The examples use SD. For HD, substitute `CMTS-enhanced-HD.exe`. For the default Steam folder, omit the path. The first command only checks the detected file. The second installs all features.

```powershell
.\CMTS-enhanced-SD.exe --status
.\CMTS-enhanced-SD.exe --patch all
```

For a different Steam library, set your own path in the first line. This example installs each fix separately.

```powershell
$game = 'D:\SteamLibrary\steamapps\common\Crypto Miner Tycoon Simulator\game.exe'
.\CMTS-enhanced-SD.exe "$game" --status
.\CMTS-enhanced-SD.exe "$game" --patch text
.\CMTS-enhanced-SD.exe "$game" --patch garage
.\CMTS-enhanced-SD.exe "$game" --patch power
.\CMTS-enhanced-SD.exe "$game" --patch cases
.\CMTS-enhanced-SD.exe "$game" --patch tools
.\CMTS-enhanced-SD.exe "$game" --patch all
```

`--status` only checks the file. The first patch saves a backup and fixes the layout. The next four add garage stacks, power buttons, component transfers and the new tools. The last reports **Already applied**, leaving the file and its timestamp alone. The older `--in-place` flag is still accepted and now describes the default.

Patches are additive. To remove individual features, restore your clean backup first. To make a separate variant, use `-o`.

```powershell
.\CMTS-enhanced-SD.exe "$game" --restore
.\CMTS-enhanced-SD.exe "$game" --patch garage -o (Join-Path (Split-Path $game) 'game-garage.exe')
```

With `-o`, the input is unchanged. A new copy inherits any fixes already present in the input file. Reusing a supported output also keeps the fixes in that file.

### Running from source

Use Python 3.10 or newer. [Download the source](https://github.com/EugeneRymarev/CMTS-enhanced/archive/refs/tags/v0.1.20.zip), extract it and open PowerShell in the directory containing `patcher.py`. Keep the extracted directory structure intact. Running the script needs no external packages.

The script preserves HD on upgrades and defaults to SD on a clean install. Add `--edition hd` or `--edition sd` to `--patch all` or `--patch tools` to choose explicitly. For HD, clone the repository with Git. The ZIP omits `gfx/hd4x`.

```powershell
python .\patcher.py --lang en
```

## What changes

### Copy equipment and repeat purchases

Choose **1** or use `--patch tools` for all additions below. **Save to a spare slot first.** Purchases spend in-game money. Restoring the EXE does not reverse saved transactions.

1. With an empty cursor, point to a corner of the area and press **Ctrl+C**. Click the opposite corner in the same facility or press **Ctrl+C** again.
2. Press **Ctrl+V**. Move the translucent equipment to the destination. Check the facing and visible contents inside each rack. The preview shows its dimensions, equipment count, missing item count and approximate cost in local currency.
3. Enable **Rotate** in the pause menu. During preview, press **R** or your current item rotation key to rotate the entire layout by 90° per press. The preview shows the angle and key. A 4×3 area with a 2×1 rack becomes a 3×4 area with a 1×2 rack. Rotation costs nothing.
4. **Left-click** to place or **right-click** to cancel. Press **Ctrl+V** again to repeat at the same angle. A new selection starts at 0°. The game checks placement, stock and funds before purchasing. If the price rises, request another preview.

**Selecting corners.** You can target either half of a rack. Point to the last tile of the last rack and check the dimensions in the preview. A 2×8 area with eight 1×2 racks can be selected from any corner.

Only equipment fully inside the rectangle is included. Workstations, racks and cabinets retain their layout, facing and nested components. Floor tiles, walls and doors are excluded. The game looks for matching assemblies or loose parts in the garage and buys missing models from the unlocked catalogue. For example, a rack with four miners needs only two new miners if the garage has an empty rack and two matching miners. The layout does not duplicate wear, software or mining jobs. The limit is 16,384 items including parts and 24 levels of nesting. Loading a save or starting a scenario clears the clipboard and salary filter.

**Shift** after placement keeps the next matching item on the cursor, including shelves and flooring. If the garage runs out, the game buys one more when available and affordable. Cancelling leaves that paid item in the garage.

**Placement priority.** For identical PCs, FPGA units and ASICs, placement uses the most worn matching garage item first. This applies to garage selection, Q, Shift, rack filling and area paste. PCs must have the same components in the same slots. Their score is the highest wear among the case and its parts. Ties preserve the existing choice.

### Research, hiring and market

- **Research.** The employee tooltip shows an estimated finish such as **~2024-01-02 00:00 (2)**. The two active researchers contribute at their individual rates, including bonuses, across facilities. Personal skills remain individual. The estimate assumes the current rate continues through future shifts and breaks.
- **Hiring.** Use **Ctrl+wheel** in candidate search to change the maximum hourly wage by 1 in local currency. Hold **Shift** as well for steps of 10. From off, scroll down to start at 100. Reduce the cap to zero to show everyone. Candidates asking exactly the limit stay visible.
- **Market.** Buy or sell up to **1,000,000,000,000** units, subject to game funds, holdings and supply. **Circulating** uses the game's issuance history, refreshed every ten game minutes or on coin change. Scroll over the coin amount or inside its input dialog. The cash field is unaffected.

**Buying.** The **Available to buy** figure beside **Circulating** accounts for the exchange limit, current holdings, funds, price and fee. **Maximum** uses the available amount to eight decimal places. The wheel uses whole steps only. With 245,000 DOGE available at a step of 100,000, Maximum selects 245,000 and the wheel stops at 200,000. Use Maximum or manual input if less than one step is available.

**Selling.** Scrolling over the quantity field or in the input dialog selects whole steps within your holdings. With 245,000 DOGE and a step of 100,000, the wheel stops at 200,000. To sell a balance smaller than one step, choose Maximum or enter the quantity manually.

| Price per coin in USD | Units per wheel step |
| --- | ---: |
| Below $1 | 100,000 |
| $1 to below $100 | 10,000 |
| $100 or more | 1,000 |

### Window fixes

The first bulk replacement row has extra room for the match count and location. This change ships with `tools`. The scenario completion menu now uses the displayed button positions. In emulation, both the unmodified game and 0.1.11 could route every button to Continue when the settings page was inactive. The exact state of the reported session remains unconfirmed. These changes were tested with automated checks and emulation. Live gameplay verification is pending.

### Keyboard controls and staff transfers

**Changing keys.** In the main menu, open **Options → Keyboard → CMTS-enhanced >** just above Back. Select Pick or buy, Rotate item or one of the four camera directions, then press a new key. Changes save immediately. **Esc** cancels capture. Assigning a key already used by another of these six actions swaps the two bindings.

Use letters, digits, arrows, Space, Tab, Backspace, navigation keys, common punctuation, keypad digits and operators, F1 or F3–F12. F2 is reserved by the game. Modifier combinations are unsupported.

Choose **Restore defaults** above **Back** to immediately reset and save **Q, R, W, A, S, D**. The three checkboxes and the game’s own shortcuts stay unchanged.

**Enabling actions.** Load a save and press **Esc** on the map. The pause menu has three independent checkboxes below **Auto pause on focus lost**. They default to off on a fresh install. Updating from 0.1.8 or 0.1.9 keeps your choices. They use physical key positions across keyboard layouts.

| Default binding | Action |
| --- | --- |
| Q  Pick or buy | With empty hands, point at a placed item and press Q. Pick up a matching item from the garage or **immediately buy one with in-game money** if none is available. |
| R  Rotate | Rotate a held item as with right-click or turn a paste preview by 90°. |
| WASD  Pan map | Hold the keys to move the camera, including diagonally. |

**Example.** Assign ↑, ←, ↓, → to the camera. S and D are now available again for the default quick save and dust map commands. Enabled actions take priority only on their assigned keys. Unchecking an action restores the original shortcuts. Remember that the pick key can immediately spend in-game money.

For example, if the garage holds two matching air conditioners, place those two with Q first. The next press buys one at the shop price. Cancelling placement keeps the purchase in the garage. Q leaves the shopping cart alone and requires sufficient funds and an available standalone model. It does not clone the contents of an installed PC.

Open the source facility’s context menu, choose **Move all staff** and select a different facility. Choosing the destination immediately transfers the employees. The founder stays behind. The option is hidden if there are no employees or no other available facilities. You can still relocate individuals as usual.

Preferences live in `%APPDATA%\CMTS\CMTS-enhanced\controls.bin`, separate from game saves. Consider testing in a spare save slot first. Restoring the EXE leaves saved purchases and transfers in place.

### Bulk motherboard replacement

Open **Replace hardware** in the facility menu and select the old and new motherboard models. Patcher option **5** covers both motherboards and cases. The command-line option remains `--patch cases`.

- The game checks CPU sockets, memory generation, GPU slots and M.2 drives. Compatible parts move to the new board. Incompatible parts and those without a free slot go to the garage and appear in Recent items.
- The patch matches as many parts as possible, giving priority to earlier items on the old board when choices are equivalent. Wear is preserved. Returned parts use the game's normal mining reset for garage storage.
- Only the empty old board is sold. With selling disabled, it also goes to the garage. Populated boards in the garage are skipped. If the game cannot find or buy an empty board, the PC stays unchanged.

**Example.** The old board has three GPUs and DDR3 RAM. The new board has two GPU slots and takes DDR4. Two GPUs stay in the PC. The third GPU and the DDR3 modules go to the garage.

**Important.** Replacement still proceeds if nothing fits. All parts go to the garage and the new board is empty. Check the build before powering it on. The limit is 128 directly attached parts per board. Save to a separate slot before the first batch. Transfers were tested in emulation.

### Bulk PC case replacement

Open **Replace hardware** in the facility menu and select the replacement case. Parts that fit move to available slots. Incompatible or excess parts keep their wear and return to the garage under Recent items.

- The motherboard stays together with its CPUs, RAM, GPUs and M.2 drives. If it cannot be installed, the entire board assembly returns to the garage.
- For example, if there is no room for an SSD, the SSD goes to the garage while a compatible PSU and motherboard move to the new case. If nothing fits, the replacement case will be empty. Check the build before powering it on.
- Only the empty old case is sold. With selling disabled, it also goes to the garage. The game skips populated cases. If an empty case cannot be obtained or purchased, the original PC stays unchanged.
- Placement uses the first available space without trying every permutation. The limit is 128 direct children per case. Parts on the motherboard do not count towards it.

**Example.** When switching from a quiet case to a dust-filter case, the SSD moves to a different bay while three GPUs stay on the same board. Save to a separate slot before the first batch. Restoring the EXE cannot undo changes to a save. Transfers were tested in an emulator, without a live game session.

### Powering up FPGA and ASIC miners

Right-click a facility and open **Software and mining**. Each of the two rows has a power button to the left of **Set target**, with the same label and styling as the AC power button.

- Click the **FPGA** row's button to start all eligible idle FPGA miners in that facility, including those in racks.
- The **ASIC** row's button starts ASIC miners only.

The action is immediate. Running devices stay on, fully worn devices are skipped, and an empty selection does nothing. Mining targets, overclock settings and AC controls stay unchanged.

Use a mouse for the new buttons. The click paths were tested in an emulator with mixed racks containing 504 FPGA and 7 ASIC miners.

### Text layout

These adjustments apply to the selected executable in every language. They were tested with Russian strings. The patch uses the game's built-in text styles and leaves translations and font files alone.

| Screen | Before | After |
| --- | --- | --- |
| Phone | Opening Messages first could make “Таинственный информатор” overflow Contacts. | Both screens initialize the same title style. The unread count fits below it. |
| Rig assembly | The case icon covered warnings and the total. | “Добавить в корзину” can wrap to two lines. The icon has reserved space. |
| Research | A long “Enables” label pushed values and icons outside the panel. | Labels and values can use separate lines. Icons keep their space. |
| Real estate | The scrollbar hid the dust percentage. | The floor description wraps before the scrollbar. |
| Scenario selection | The start prompt overlapped the sliders. | The prompt is centered on the map. Other screens keep their sidebar spacing. |

### Garage

- Matching items with zero wear share one cell per garage tab, even across purchase batches or after dismantling. A click selects one real item. When only one remains, the badge disappears. The store is unchanged.
- Every worn item has its own cell, even when two wear values match. An amber percentage in the lower right shows wear. Positive wear below 0.01% reads `<0.01%`. Only fully worn items show `100%`.
- “Полка 2x1 #4” and “Полка 2x1 #11” can stack. For comparison only, the patch ignores a trailing space, `#` and ASCII digits after a nonempty name. A custom name with that ending follows the same rule. “Полка 3x1 #4” and “Rack #2B” keep their distinguishing text.
- Item definition, base name, price, overclock and relevant state must match. Populated rigs, items with pending tasks and items carrying custom data stay separate. The inventory and save format do not change.
- Counts are per tab. **Recent items** has a limit of 200 individual entries before grouping. More than 65,536 distinct cells on one tab causes a fallback to the game's normal grid.

| Example from a saved inventory | Before | After |
| --- | ---: | ---: |
| Infrastructure | 22 cells | 1 stack of 22 tiles |
| Furniture | 9 cells | 8 shelves in one stack and 1 plant |
| Recent items | 31 cells | 3 cells |

In a second inventory after dismantling, 20 of 22 air conditioners had zero wear and formed one stack. The remaining two had separate badges reading `2.66%` and `3.54%`. Both the garage-only and combined patches were tested in an emulator using saved item data.

## Before and after

<a id="sd-hd"></a>

### 40–44 · SD and HD ×4

The first four comparisons render the original SD and 0.1.17 HD atlases at matching scales. Left is SD, right is HD. The SD release keeps the left-hand appearance.

#### 40. Employees

![Employees](docs/compare/sd-hd-40.png)

| Before | After |
| --- | --- |
| SD uses the original character art. | HD ×4 adds detail to faces, hair and clothing in the same poses. |

#### 41. Rooms and hardware

![Rooms and hardware](docs/compare/sd-hd-41.png)

| Before | After |
| --- | --- |
| The original room uses SD walls, racks and furniture. | The HD room uses the same floor plan and camera. Compare the wall panels, shelving and desk. |

#### 42. Graphics cards

![Graphics cards](docs/compare/sd-hd-42.png)

| Before | After |
| --- | --- |
| Two SD cards with three and two fans. | The HD sprites show individual fan blades and the edges of each shroud. |

#### 43. Interface icons

![Interface icons](docs/compare/sd-hd-43.png)

| Before | After |
| --- | --- |
| Garage, market, phone and settings use the original green buttons. | HD gives each symbol its own color on a dark button. |

**Updated HD icons.** Version 0.1.20 centers the X and aligns the chair back and legs. If older icons remain, close the game, move `build.png` and `pack.png` from `gfx/hd4x` to a separate backup folder, then run HD and choose **1** again.

#### 44. Choose graphics by category

![Choose graphics by category](docs/compare/en-44.svg)

| Before | After |
| --- | --- |
| Every category uses SD in the original game and in 0.1.20 SD. | **0.1.20 HD only.** In **Esc → Graphics HD / SD**, pick All HD, All SD or mix 12 categories. The game remembers your choices. |

<a id="gameplay-17"></a>

### 45–54 · Gameplay in both editions

These diagrams illustrate the actions with example values.

#### 45. Equipment animations

![Equipment animations](docs/compare/en-45.svg)

| Before | After |
| --- | --- |
| Fans kept spinning even at a distance. | In Esc, freeze equipment animations at all times or only at the two extra zoom levels. In automatic mode they resume as you zoom back in. |

#### 46. Camera zoom

![Camera zoom](docs/compare/en-46.svg)

| Before | After |
| --- | --- |
| The previous limit shows only the middle of a large farm in this example. | Zoom out to 75% or 50% of the previous minimum scale. The outline marks the visible area. |

#### 47. Move and rotate a group

![Move and rotate a group](docs/compare/en-47.svg)

| Before | After |
| --- | --- |
| Moving three racks took three separate moves. | Press **Ctrl+X** at one corner and click the opposite corner. Rotate with **R** when enabled. Click to move the original items or right-click to cancel. |

#### 48. Paste into a busy room

![Paste into a busy room](docs/compare/en-48.svg)

| Before | After |
| --- | --- |
| A single occupied position could stop the entire paste. | The in-game dialog offers free positions only or replacement where allowed. Replaced equipment goes to the garage. Walls stay in place. |

#### 49. Assembled racks from the garage

![Assembled racks from the garage](docs/compare/en-49.svg)

| Before | After |
| --- | --- |
| An earlier test build could queue mounting jobs again for an assembled rack. | **Ctrl+V** keeps the mounting state of matching assemblies. Newly attached devices still need installation. |

#### 50. Resize a room

![Resize a room](docs/compare/en-50.svg)

| Before | After |
| --- | --- |
| Changing a boundary required laying individual tiles. | Hold **Alt** and drag the foot of a wall. Expanding uses concrete, shrinking uses pavement. Review the cost before releasing. Wait for the builder. |

#### 51. Available to buy

![Available to buy](docs/compare/en-51.svg)

| Before | After |
| --- | --- |
| The limit appeared only after opening Buy. | The market also shows it beside circulating supply when browsing or selling. |

#### 52. Mouse wheel hint

![Mouse wheel hint](docs/compare/en-52.svg)

| Before | After |
| --- | --- |
| The quantity field gave no clue that scrolling worked. | A mouse icon marks the buy and sell input. For DOGE below $1, one tick adds 100,000 within the available limit. |

#### 53. Salary filter

![Salary filter](docs/compare/en-53.svg)

| Before | After |
| --- | --- |
| Changing the maximum could trigger a `getSkillLevel` crash. | **Ctrl + wheel** refreshes the current pool. Candidates asking exactly the maximum remain visible. |

#### 54. When only part of a move fits

![When only part of a move fits](docs/compare/en-54.svg)

| Before | After |
| --- | --- |
| Three racks are selected, but only two fit at the destination. | Confirm to move two and store the third in the garage. Cancel to keep all three at their original locations. |

### 01–39 · Earlier releases

The diagrams compare the original game or an earlier patch with 0.1.16. Values are examples. Figures 31–36 use the Russian labels that exposed the layout issues.

<details>
<summary><strong>01–03 · Placement preview</strong></summary>

#### 01. Preview before placing

![Ctrl+V shows the layout and facing of each unit inside the selection](docs/compare/en-01.png)

| Before | After |
| --- | --- |
| Only the selection corners showed the destination. | Ctrl+V draws translucent equipment, including visible rack contents. Move the pointer to check alignment before clicking. |

#### 02. Selecting the last tile

![Selecting the last tile before and after](docs/compare/en-02.png)

| Before | After |
| --- | --- |
| A rack could snap the far corner to its first tile. A 2×8 selection became 2×7. | Either half of a rack can be a corner. All eight 1×2 racks fit in a 2×8 selection. |

#### 03. Rotate the layout

![Rotate the layout before and after](docs/compare/en-03.png)

| Before | After |
| --- | --- |
| A copied layout kept its original orientation. | Enable Rotate and press R before placing to turn the whole area by 90°. A 4×3 footprint becomes 3×4. |

</details>

<details>
<summary><strong>04–06 · Copying equipment</strong></summary>

#### 04. Copy a group

![Copy a group before and after](docs/compare/en-04.png)

| Before | After |
| --- | --- |
| Rebuilding a row meant placing each unit separately. | Press Ctrl+C at one corner, click the opposite corner, then press Ctrl+V. Repeat Ctrl+V for another copy. |

#### 05. Copy a filled assembly

![Copy a filled assembly before and after](docs/compare/en-05.png)

| Before | After |
| --- | --- |
| Picking one model did not reproduce its contents. | Area copy keeps nested hardware and slot positions in workstations, racks and cabinets. Software and wear are excluded. |

#### 06. Buy only missing parts

![Buy only missing parts before and after](docs/compare/en-06.png)

| Before | After |
| --- | --- |
| The player had to check inventory and buy each missing model. | With an empty rack and two of four miners in stock, confirmation buys only the two missing miners. Right-click cancels. |

</details>

<details>
<summary><strong>07–09 · Continuous placement</strong></summary>

#### 07. Repeat with Shift

![Repeat with Shift before and after](docs/compare/en-07.png)

| Before | After |
| --- | --- |
| The cursor emptied when the matching stock ran out. | Hold Shift while placing to buy the next available unit automatically. Cancelling leaves the paid unit in the garage. |

#### 08. Place another shelf

![Place another shelf before and after](docs/compare/en-08.png)

| Before | After |
| --- | --- |
| The hint promised another shelf but the cursor could clear. | Shift selects another shelf of the same model and buys one if the garage is empty. |

#### 09. Continue flooring

![Continue flooring before and after](docs/compare/en-09.png)

| Before | After |
| --- | --- |
| Running out of floor tiles interrupted placement. | Shift replenishes the same floor covering when it is available and affordable. |

</details>

<details>
<summary><strong>10–12 · Garage inventory</strong></summary>

#### 10. Garage stacks

![Garage stacks before and after](docs/compare/en-10.png)

| Before | After |
| --- | --- |
| Eight matching shelves occupied eight cells. | Matching unused items share a cell and count. One click takes a single item. |

#### 11. Wear after dismantling

![Wear after dismantling before and after](docs/compare/en-11.png)

| Before | After |
| --- | --- |
| Returned devices could appear as indistinguishable single items. | Zero-wear matches regroup. Each worn device has a separate amber percentage, even if another device has equal wear. |

#### 12. Most worn first

![Most worn first before and after](docs/compare/en-12.png)

| Before | After |
| --- | --- |
| The first match could leave older equipment unused. | Among identical PCs, FPGA or ASIC units, the most worn is placed first. For PCs the most worn part determines the score. |

</details>

<details>
<summary><strong>13–15 · Market limits</strong></summary>

#### 13. Trade ceiling

![Trade ceiling before and after](docs/compare/en-13.png)

| Before | After |
| --- | --- |
| A trade stopped at 100,000 coins, even for low-priced assets. | The ceiling is one trillion coins per order, subject to the game’s balance and supply checks. |

#### 14. Circulating supply

![Circulating supply before and after](docs/compare/en-14.png)

| Before | After |
| --- | --- |
| The panel showed personal holdings without total issuance. | Circulating shows the game’s issuance estimate, refreshed on coin changes or every ten game minutes. |

#### 15. Available to buy

![Available to buy before and after](docs/compare/en-15.png)

| Before | After |
| --- | --- |
| Maximum could suggest a quantity the exchange rejected. | The label and Maximum use the same limit based on holdings, funds, price, fees and exchange availability. |

</details>

<details>
<summary><strong>16–18 · Trading with the wheel</strong></summary>

#### 16. Wheel step by price

![Wheel step by price before and after](docs/compare/en-16.png)

| Before | After |
| --- | --- |
| The player had to type each new quantity. | Scroll over the quantity or inside its editor. Steps are 100,000 below $1, 10,000 from $1 to under $100, and 1,000 from $100. |

#### 17. Buy in whole steps

![Buy in whole steps before and after](docs/compare/en-17.png)

| Before | After |
| --- | --- |
| The wheel could go beyond the amount available to buy. | With 245,000 DOGE available, the last full step is 200,000. Maximum selects 245,000. |

#### 18. Sell within the balance

![Sell within the balance before and after](docs/compare/en-18.png)

| Before | After |
| --- | --- |
| A wheel step could exceed the wallet balance. | With 85,000 DOGE and a step of 100,000, the wheel stops at zero. Use Maximum or type the remainder. |

</details>

<details>
<summary><strong>19–21 · Map controls</strong></summary>

#### 19. Pick or buy with Q

![Pick or buy with Q before and after](docs/compare/en-19.png)

| Before | After |
| --- | --- |
| Finding a matching model required opening the garage or shop. | Hover over equipment and press Q. A garage match comes first. Otherwise the game immediately buys an available model if funds permit. |

#### 20. Rotate one item

![Rotate one item before and after](docs/compare/en-20.png)

| Before | After |
| --- | --- |
| Rotation during placement required a right-click. | Enable Rotate in the pause menu. R performs the same turn while an item is held. |

#### 21. Pan the map

![Pan the map before and after](docs/compare/en-21.png)

| Before | After |
| --- | --- |
| Camera movement was unavailable on WASD. | Enable Pan map and hold WASD. Combine directions to move diagonally. |

</details>

<details>
<summary><strong>22–24 · Keyboard settings</strong></summary>

#### 22. Shortcut conflicts

![Shortcut conflicts before and after](docs/compare/en-22.png)

| Before | After |
| --- | --- |
| S or D could trigger quick save or dust view during camera movement. R could move the founder. | Enabled actions take priority. Switching them off restores the original shortcuts. |

#### 23. Rebind six keys

![Rebind six keys before and after](docs/compare/en-23.png)

| Before | After |
| --- | --- |
| The added commands used fixed keys. | Open Options, Keyboard, CMTS-enhanced. Choose an action and press a key. Existing duplicate assignments swap. |

#### 24. Reset bindings

![Reset bindings before and after](docs/compare/en-24.png)

| Before | After |
| --- | --- |
| Restoring defaults required reassigning six keys. | Restore defaults resets Q, R and WASD together and preserves all three checkboxes. |

</details>

<details>
<summary><strong>25–27 · Hardware management</strong></summary>

#### 25. Power up miners

![Power up miners before and after](docs/compare/en-25.png)

| Before | After |
| --- | --- |
| Idle FPGA and ASIC miners had to be started individually. | Use the separate Power on buttons under Software and mining. Each starts only its own type in the selected facility, skipping fully worn units. |

#### 26. Replace PC cases

![Replace PC cases before and after](docs/compare/en-26.png)

| Before | After |
| --- | --- |
| Selling the removed case could take its contents with it. | Compatible parts transfer. Excess parts go to the garage. A motherboard that cannot fit returns with its attached components. |

#### 27. Replace motherboards

![Replace motherboards before and after](docs/compare/en-27.png)

| Before | After |
| --- | --- |
| A board swap could remove its CPU, memory and GPUs. | Compatible components transfer. In a three-GPU build with only two new slots, the third GPU returns to the garage. |

</details>

<details>
<summary><strong>28–30 · Staff and research</strong></summary>

#### 28. Move staff together

![Move staff together before and after](docs/compare/en-28.png)

| Before | After |
| --- | --- |
| Employees had to be reassigned individually. | Choose Move all staff from the facility menu and select the destination. The founder stays at the original site. |

#### 29. Research completion

![Research completion before and after](docs/compare/en-29.png)

| Before | After |
| --- | --- |
| The tooltip showed remaining time for one worker. | The estimate combines active contributors and bonuses across facilities. The count is in parentheses. Breaks can change the date. |

#### 30. Filter by hourly pay

![Filter by hourly pay before and after](docs/compare/en-30.png)

| Before | After |
| --- | --- |
| Candidates over budget remained in the results. | Ctrl+wheel changes the ceiling by one. Add Shift for ten. Equal rates stay visible. Zero removes the filter. |

</details>

<details>
<summary><strong>31–33 · Interface layout</strong></summary>

#### 31. Phone contacts

![Phone contacts before and after](docs/compare/en-31.png)

| Before | After |
| --- | --- |
| A long name could overflow after opening Messages first. | Contacts and Messages use consistent title styles. The unread count stays on its own line. |

#### 32. Rig assembly

![Rig assembly before and after](docs/compare/en-32.png)

| Before | After |
| --- | --- |
| The case icon obscured warnings and the total price. | The icon has reserved space. The cart button can use two lines without squeezing the text. |

#### 33. Research dependencies

![Research dependencies before and after](docs/compare/en-33.png)

| Before | After |
| --- | --- |
| A long label pushed a prerequisite out of the panel. | Labels and values can wrap separately. Status icons remain visible. |

</details>

<details>
<summary><strong>34–36 · More room for text</strong></summary>

#### 34. Real estate

![Real estate before and after](docs/compare/en-34.png)

| Before | After |
| --- | --- |
| The scrollbar could cover the dust percentage. | The floor description wraps inside the card, leaving the scrollbar clear. |

#### 35. Scenario selection

![Scenario selection before and after](docs/compare/en-35.png)

| Before | After |
| --- | --- |
| The start prompt covered the last slider labels. | The prompt is centered on the map, away from the sliders. |

#### 36. Bulk replacement rows

![Bulk replacement rows before and after](docs/compare/en-36.png)

| Before | After |
| --- | --- |
| The match count overlapped the next instruction. | An extra line keeps the count and location above the replacement row. |

</details>

<details>
<summary><strong>37–39 · Menus and installation</strong></summary>

#### 37. Scenario completion

![Scenario completion before and after](docs/compare/en-37.png)

| Before | After |
| --- | --- |
| All four buttons could resume the game when the settings page was inactive. | Each click uses the visible button bounds. The four actions are distinct in the reproduced state. |

#### 38. Install and restore

![Install and restore before and after](docs/compare/en-38.png)

| Before | After |
| --- | --- |
| Launching a separate modified copy could require Steam launch options. | The patcher backs up game.exe before changing it. Steam uses Play as usual. Menu item 6 restores the backup. |

#### 39. Selective updates

![Selective updates before and after](docs/compare/en-39.png)

| Before | After |
| --- | --- |
| A one-off modified build bundled changes together. | Choose all or individual modules. Reapplying an installed change leaves the file untouched. Unknown builds are rejected. |

</details>

## Compatibility and troubleshooting

- **Supported build.** The original is 4,329,984 bytes. Its SHA-256 is `f0433ec164f4e89c424810ebf31e2a9746acce255fdc1ea42d1ee983f2be21e7`. The exact file matters even if the version label matches. The patcher checks the [supported builds](cmts/game.py) and [gameplay tool hashes](cmts/payloads/).
- **Earlier patches.** The patcher recognizes v3 (text), v4 and both v5 garage variants shipped with 0.1 and 0.1.1. Requesting `text` keeps the installed garage version. Use `garage` or `all` to update it.
- **Unsupported or modified build.** Stop and check the path. Unknown inputs, outputs and backups are rejected. There is no force option. After a game update, check the new executable with `--status` before applying any fixes.
- **Access denied.** Close the game. Use `-o` with a writable folder if needed, then put the verified copy next to the game assets before launching it. Files with links and unrelated existing outputs are refused.
- **Nothing changed.** Check the actual launch target with `--status`. Check for an old Steam launch option pointing to `game-ui.exe`.
- **Report a problem** in [Issues](https://github.com/EugeneRymarev/CMTS-enhanced/issues) with the game version, language, chosen mode, SHA-256 and reproduction steps. Remove personal paths. Do not attach game binaries or saves.

## Development

### Project layout

| Path | Purpose |
| --- | --- |
| [patcher.py](patcher.py) | Entry point, menu, file verification, backups and replacement of `game.exe` |
| [cmts/](cmts/) | [Build detection](cmts/game.py), [component transfers](cmts/cases.py), [gameplay tools](cmts/tools.py) and [renderer linking](cmts/renderer.py) |
| [cmts/catalog.py](cmts/catalog.py) | SD and HD upgrade order |
| [cmts/payloads/](cmts/payloads/) | Compiled modules and [previous versions](cmts/payloads/legacy/) for upgrading existing installations |
| [native/](native/README.md) | C sources including [placement and cabinet filling](native/placement/) and [graphics](native/graphics/) |
| [docs/](docs/) | [Rack planner](docs/CMTS-Layouts.html) and illustrations |
| `gfx/hd4x/` | HD textures in the full checkout. The SD source archive omits them |
| [tests/](tests/) | Patcher, gameplay and planner tests |
| [windows/](windows/) | Standalone EXE build script and version resource |

### Checks from the project root

```powershell
python -m unittest discover -s tests -v
node tests/test_planner.cjs
# Optional integration test with your own clean executable, read-only
$env:CMTS_ORIGINAL = $game
python -m unittest discover -s tests -v
```

The integration test checks different patch orders, repeated application and separation of the features in the original code section. It skips when `CMTS_ORIGINAL` is unset. The repository contains no game executable, translation or saves.

To run the optional garage, power and transfer tests, install `unicorn==2.1.4` with pip and rerun the test suite. These tests exercise grouping, wear labels, selective power control and component transfers with synthetic items and need no game files.

### Building the Windows x64 executable

Tested with Python 3.12.10 x64 and PyInstaller 6.17.0. Use a full Git clone to build both editions. The script writes `CMTS-enhanced-SD.exe` and `CMTS-enhanced-HD.exe` to `dist`. For a single edition use `-Edition SD` or `-Edition HD`.

```powershell
python -m pip install pyinstaller==6.17.0
.\windows\build.ps1 -Edition Both
```
