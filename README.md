# CMTS-enhanced

**English** · [Русский](README.ru.md) · [Project on GitHub](https://github.com/EugeneRymarev/CMTS-enhanced)

An unofficial Python patcher for **Crypto Miner Tycoon Simulator 5.3.1, Windows x64**. Choose text layout fixes, garage item stacks or both. The default command writes a separate `game-ui.exe` and leaves `game.exe` intact.

![Diagram showing eight shelves and a plant grouped into two garage cells](docs/garage.svg)

*Garage example. Eight matching shelves share a cell with a count of 8. A plant keeps its own cell. This diagram illustrates the grouping rule.*

## Quick start

1. Close the game. Use **Python 3.10 or newer**. No packages or network connection are needed to run the patcher.
2. [Download the repository ZIP](https://github.com/EugeneRymarev/CMTS-enhanced/archive/refs/heads/main.zip), extract it, and open PowerShell in the folder containing `patcher.py` and `cmts531.py`. Keep those files together.
3. Run the menu and enter the path to your own `game.exe` or game directory. If the original is in the current folder or next to the script, the patcher finds it there.

```powershell
python .\patcher.py --lang en
```

| Menu | Option | Changes on a clean build |
| --- | --- | --- |
| 1 | `--patch text` | Five UI layout fixes from v3 |
| 2 | `--patch garage` | Garage stacking with the v5 matching rules |
| 3 | `--patch all` | Both features, identical to the combined v5 build |
| 0 | | Exit without writing |

**Start the patched copy.** Keep Steam running and launch `game-ui.exe` from the game folder. The patcher does not change Steam launch options. If Steam starts the original instead, set the game's launch options to the following line, adjusting the path for your library. Save any previous setting first.

```text
"C:\Program Files (x86)\Steam\steamapps\common\Crypto Miner Tycoon Simulator\game-ui.exe" %command%
```

To go back, restore the previous launch options and launch `game.exe`. You can remove the separate copy after closing the game.

## Command examples

Run these from the extracted project directory. Adjust the first line for your installation. If your Python launcher is `py`, substitute `py -3` for `python`.

```powershell
$game = 'C:\Program Files (x86)\Steam\steamapps\common\Crypto Miner Tycoon Simulator\game.exe'
python .\patcher.py "$game" --status
python .\patcher.py "$game" --patch text
python .\patcher.py "$game" --patch garage
python .\patcher.py "$game" --patch all
python .\patcher.py (Join-Path (Split-Path $game) 'game-ui.exe') --status
```

The first patch creates a text-only copy. The second adds garage stacks to that copy. The third reports **Already applied** and leaves the file and its timestamp alone. `--status` checks only the specified file, so the original still reports `original`.

Selections are **additive**. To keep separate variants, start each command from the original and use different, unused output paths.

```powershell
$folder = Split-Path $game
python .\patcher.py "$game" --patch text -o "$folder\game-text.exe"
python .\patcher.py "$game" --patch garage -o "$folder\game-garage.exe"
```

An explicit `-o` can also copy a supported, already patched input to a new name. To update a file directly, use the next section.

### Replace the selected EXE and restore it

This mode is optional. To launch a modified `game.exe` through Steam's normal entry, first remove any launch option pointing to a separate copy.

```powershell
python .\patcher.py "$game" --patch all --in-place
python .\patcher.py "$game" --status
# Later, with the game closed
python .\patcher.py "$game" --restore
```

Before the first in-place change the patcher saves `game.exe.cmts.bak` in the same directory. It never overwrites that backup. Restore returns the selected EXE to the state in its backup and keeps the backup. If you started with a supported patched file, the backup can itself be patched. Restore does not remove separate copies or change launch options.

## What changes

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

- Matching items share one cell in each garage tab. A click selects one real item. When only one remains, the badge disappears. The store is unchanged.
- “Полка 2x1 #4” and “Полка 2x1 #11” can stack. For comparison only, v5 ignores a trailing space, `#` and ASCII digits after a nonempty name. A custom name with that ending follows the same rule. “Полка 3x1 #4” and “Rack #2B” keep their distinguishing text.
- Item definition, base name, wear, price, overclock and relevant state must match. Populated rigs, items with pending tasks and items carrying custom data stay separate. The inventory and save format do not change.
- Counts are per tab. **Recent items** has a limit of 200 individual entries before grouping. More than 65,536 distinct cells on one tab causes a fallback to the game's normal grid.

| Example from a saved inventory | Before | After |
| --- | ---: | ---: |
| Infrastructure | 22 cells | 1 stack of 22 tiles |
| Furniture | 9 cells | 8 shelves in one stack and 1 plant |
| Recent items | 31 cells | 3 cells |

The player confirmed the combined v5 garage in game. The counts above and the garage-only build were checked with the grid in an emulator.

## Compatibility and troubleshooting

- **Supported build.** The original is 4,329,984 bytes. Its SHA-256 is `f0433ec164f4e89c424810ebf31e2a9746acce255fdc1ea42d1ee983f2be21e7`. The exact file matters even if the version label matches. All supported hashes are listed in [cmts531.py](cmts531.py).
- **Earlier patches.** The patcher recognizes v3 as text-only, v4 as text plus older garage logic, and v5 as both. Requesting `garage` or `all` upgrades v4. Requesting `text` leaves v4 unchanged.
- **Unsupported or modified build.** Stop and check the path. Unknown inputs, outputs and backups are rejected. There is no force option. After a game update, check the new original before launching an older copy.
- **Access denied.** Close the game. Use `-o` with a writable folder if needed, then put the verified copy next to the game assets before launching it. Files with links and unrelated existing outputs are refused.
- **Nothing changed.** Check the actual launch target with `--status`. An unchanged original and a patched copy can coexist. A new output path starts a separate variant.
- **Report a problem** in [Issues](https://github.com/EugeneRymarev/CMTS-enhanced/issues) with the game version, language, chosen mode, SHA-256 and reproduction steps. Remove personal paths. Do not attach game binaries or saves.

## Development

[patcher.py](patcher.py) handles the menu, file checks, backup and replacement. [cmts531.py](cmts531.py) contains the build-specific edits and annotated x64 instructions. A complete SHA-256 check guards each input and result. The program stages changes in the destination directory and checks the result again after writing.

```powershell
python -m unittest discover -s tests -v
# Optional integration test with your own clean executable, read-only
$env:CMTS_ORIGINAL = $game
python -m unittest discover -s tests -v
```

The integration test checks both patch orders, repeated application and separation of the two features in the original code section. It skips when `CMTS_ORIGINAL` is unset. The repository contains no game executable, assets, translation or saves.
