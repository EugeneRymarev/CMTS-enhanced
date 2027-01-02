"""CMTS-enhanced command line and interactive patcher. Python 3.10+, no dependencies."""
import argparse
import hashlib
import locale
import os
from pathlib import Path
import stat
import sys
import tempfile

from cmts import game, textures

VERSION = "0.1.19"


def bundled_edition():
    if not getattr(sys, "frozen", False):
        return "auto"
    return "hd" if textures.BUNDLE.is_dir() else "sd"


DEFAULT_GAME_DIR = Path(
    r"C:\Program Files (x86)\Steam\steamapps\common\Crypto Miner Tycoon Simulator"
)


class PatchError(Exception):
    """A precondition failed. Leave the destination alone."""


def tr(en, ru):
    return ru if language == "ru" else en


language = "en"


MENU = {"1": game.ALL, "2": game.TEXT, "3": game.GARAGE, "4": game.POWER, "5": game.CASES}


def label(state):
    if state == game.TOOLS:
        return tr("controls, staff transfers and gameplay tools", "управление, перевод сотрудников и игровые инструменты")
    if state in game.WITHOUT_TOOLS:
        base = game.WITHOUT_TOOLS[state]
        suffix = f" (0.1.{game.TOOL_REVISION[state]})" if state not in game.WITH_TOOLS.values() else " (SD)"
        prefix = "" if base == game.ORIGINAL else label(base) + " + "
        return prefix + label(game.TOOLS) + suffix
    if state == game.CASES:
        return tr("bulk case and motherboard transfers",
                  "перенос деталей при массовой замене корпусов и материнских плат")
    if state in game.PARTIAL_BOARDS.values():
        base = game.WITHOUT_CASES[state]
        old = tr("partial transfers for motherboards only (0.1.6)",
                 "частичный перенос только для материнских плат (0.1.6)")
        return old if base == game.ORIGINAL else label(base) + " + " + old
    if state in game.STRICT_CASES.values():
        base = game.WITHOUT_CASES[state]
        old = tr("transfers only if all parts fit (0.1.5)", "перенос только при полной совместимости (0.1.5)")
        return old if base == game.ORIGINAL else label(base) + " + " + old
    if state in game.OLD_CASES.values():
        base = game.WITHOUT_CASES[state]
        old = tr("case transfers only (0.1.4)", "перенос только для корпусов (0.1.4)")
        return old if base == game.ORIGINAL else label(base) + " + " + old
    if state in game.WITHOUT_CASES:
        return label(game.WITHOUT_CASES[state]) + " + " + label(game.CASES)
    if state == game.POWER:
        return tr("FPGA and ASIC power buttons", "кнопки включения FPGA и ASIC")
    if state in game.WITHOUT_POWER:
        return label(game.base_state(state)) + " + " + label(game.POWER)
    return {
        game.ORIGINAL: tr("original", "оригинал"),
        game.TEXT: tr("text layout", "текст"),
        game.GARAGE: tr("garage stacks", "стопки в гараже"),
        game.UI: tr("text + garage", "текст + гараж"),
        game.LEGACY: tr("v4 (old garage)", "v4 (старый гараж)"),
        game.OLD_GARAGE: tr("garage 0.1/0.1.1", "гараж 0.1/0.1.1"),
        game.OLD_ALL: tr("text + garage 0.1/0.1.1", "текст + гараж 0.1/0.1.1"),
    }[state]


def read_known(path, optional=False):
    """Accept only regular, local game files with a supported complete digest."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        if optional:
            return None
        raise PatchError(tr("File not found", "Файл не найден") + f" — {path}") from None
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink > 1
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise PatchError(tr("Expected a regular file without links",
                            "Нужен обычный файл без ссылок") + f" — {path}")
    if info.st_size > game.ORIGINAL_SIZE + 0x60000:
        raise PatchError(tr("Unsupported file size", "Неподдерживаемый размер файла") + f" — {path}")
    data = path.read_bytes()
    if game.identify(data) is None:
        raise PatchError(tr("Unsupported or modified build", "Неизвестная или изменённая сборка")
                         + f" — {path}\nSHA-256 {hashlib.sha256(data).hexdigest()}")
    return data


def publish(path, data, previous, mode):
    """Stage a verified file next to its destination. Never truncate the live file."""
    stream = tempfile.NamedTemporaryFile(dir=path.parent, prefix=".cmts-", delete=False)
    staged = Path(stream.name)
    try:
        with stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if staged.read_bytes() != data:
            raise PatchError(tr("Temporary file verification failed",
                                "Не удалось проверить временный файл"))
        if os.name != "nt":
            staged.chmod(stat.S_IMODE(mode) & 0o777)
        if read_known(path, optional=True) != previous:
            raise PatchError(tr("Destination changed during patching",
                                "Целевой файл изменился во время работы") + f" — {path}")
        if previous is not None:
            os.replace(staged, path)
        elif os.name == "nt":
            os.rename(staged, path)  # Windows refuses to replace an existing file.
        else:
            os.link(staged, path)
            staged.unlink()
        if read_known(path) != data:
            raise PatchError(tr("Final verification failed", "Итоговая проверка не пройдена"))
    finally:
        staged.unlink(missing_ok=True)


def backup_for(path):
    return path.with_name(path.name + ".cmts.bak")


def ensure_backup(path, data):
    backup = backup_for(path)
    saved = read_known(backup, optional=True)
    if saved is None:
        publish(backup, data, None, path.stat().st_mode)
        print(tr("Backup created", "Создана резервная копия"), backup)
    elif not game.includes(game.identify(data), game.identify(saved)):
        raise PatchError(tr("Conflicting backup", "Несовместимая резервная копия") + f" — {backup}")


def restore(path):
    current = read_known(path)
    backup = read_known(backup_for(path))
    if current == backup:
        print(tr("Already restored. No changes.", "Файл уже восстановлен. Изменений нет."))
        return
    if not game.includes(game.identify(current), game.identify(backup)):
        raise PatchError(tr("Backup does not match this installation",
                            "Резервная копия не подходит для этой установки"))
    publish(path, backup, current, path.stat().st_mode)
    print(tr("Restored", "Восстановлено"), path, f"({label(game.identify(backup))})")


def install_hd(directory):
    for path in textures.install(directory):
        print(tr("Kept existing HD texture", "Сохранена существующая HD-текстура"), path)


def apply(source, request, *, output=None, edition="auto"):
    if request not in game.MODES:
        raise PatchError(tr("Invalid selection", "Некорректный выбор"))
    original = read_known(source)
    current = game.identify(original)
    in_place = output is None
    dest = source if in_place else output
    if dest.suffix.lower() != ".exe":
        raise PatchError(tr("The output must end in .exe", "Выходной файл должен иметь расширение .exe"))
    old = original if in_place else read_known(dest, optional=True)
    if not in_place and old is not None and source.samefile(dest):
        raise PatchError(tr("Omit --output to patch the input file",
                            "Для изменения входного файла уберите --output"))
    if old is not None and not in_place and game.identify(old) == game.ORIGINAL:
        raise PatchError(tr("Output contains an original game. Choose a different output name.",
                            "По этому пути лежит оригинал игры. Выберите другое имя."))
    existing = game.identify(old) if old is not None else game.ORIGINAL
    wanted = game.combine(current, existing, request)
    with_tools = request in (game.ALL, game.TOOLS)
    if with_tools:
        wanted = game.select_edition(wanted, edition)
    hd = with_tools and edition == "hd"
    if old is not None and wanted == existing:
        if hd:
            install_hd(dest.parent)
        print(tr("Already applied to the EXE.", "Уже применено к EXE."),
              dest, f"({label(existing)})")
        return
    # Older garage code can come from either file. Use it as the seed when
    # the user is only adding power, cases or text and wants to retain that version.
    seed = original
    base = game.base_state(wanted)
    if base in (game.LEGACY, game.OLD_GARAGE, game.OLD_ALL):
        if game.base_state(current) not in (base, game.OLD_GARAGE):
            seed = old
    result = game.build_target(seed, wanted)
    if game.identify(result) != wanted:
        raise PatchError(tr("Unexpected output", "Непредвиденный результат"))
    if in_place:
        ensure_backup(source, original)
    if read_known(source) != original:
        raise PatchError(tr("Input changed during patching", "Входной файл изменился во время работы"))
    if hd:
        install_hd(dest.parent)
    publish(dest, result, old, source.stat().st_mode)
    print(tr("Verified", "Проверено"), dest, f"({label(wanted)})")
    print("SHA-256", game.SHA256[wanted])


def menu(can_restore=False, edition="auto"):
    print(tr("Select an action", "Выберите действие"))
    print(tr("  1. All features", "  1. Всё"))
    print(tr("     Includes controls, staff transfers, copying, Shift purchases, research, hiring and market tools.",
             "     Также управление, перевод сотрудников, копирование, покупки с Shift, исследования, найм и рынок."))
    if edition == "hd":
        print(tr("     HD x4 textures and 12 graphics settings.",
                 "     Текстуры HD ×4 и 12 настроек графики."))
    elif edition == "sd":
        print(tr("     SD edition. Uses the original game graphics.",
                 "     Версия SD. Используется оригинальная графика игры."))
    else:
        print(tr("     Keeps HD on HD installations. New installations use SD.",
                 "     Сохраняет HD при обновлении. Для чистой игры используется SD."))
    for number, feature in MENU.items():
        if feature != game.ALL:
            title = label(feature)
            print(f"  {number}. {title[:1].upper()}{title[1:]}")
    print(tr("     Incompatible and excess parts go to the garage in both types of swap.",
             "     При обеих заменах несовместимые и лишние детали попадут в гараж."))
    restore_label = tr("  6. Restore from backup", "  6. Восстановление из резервной копии")
    if not can_restore:
        restore_label += tr(" (unavailable)", " (недоступно)")
    print(restore_label)
    print(tr("  7. Exit", "  7. Выход"))
    while True:
        choice = input("> ").strip()
        if choice in ("", "0", "7"):
            return None
        if choice == "6":
            if can_restore:
                return "restore"
            print(tr("Restore requires an in-place backup. Choose another action.",
                     "Для восстановления нужна резервная копия рядом с игрой. Выберите другое действие."))
        elif choice in MENU:
            return MENU[choice]


def get_path(value):
    if value is None:
        app = Path(sys.executable if getattr(sys, "frozen", False) else __file__)
        for folder in (DEFAULT_GAME_DIR, app.resolve().parent, Path.cwd()):
            if (folder / "game.exe").is_file():
                return folder / "game.exe"
        print(tr("Game not found in the default Steam folder",
                 "Игра не найдена в стандартной папке Steam"), DEFAULT_GAME_DIR)
        value = input(tr("Path to game.exe or game directory\n",
                         "Путь к game.exe или папке игры\n") + "> ").strip().strip('"')
        if not value:
            raise PatchError(tr("No path provided", "Не указан путь"))
    path = Path(value).expanduser()
    if path.is_dir():
        path = path / "game.exe"
    if path.suffix.lower() != ".exe":
        raise PatchError(tr("Select a game .exe file", "Выберите файл игры с расширением .exe"))
    return path


def main(argv=None):
    global language
    language = "ru" if (locale.getlocale()[0] or "").lower().startswith("ru") else "en"
    pre = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    pre.add_argument("--lang", choices=("en", "ru"), default=language, help="English / Русский")
    language = pre.parse_known_args(argv)[0].lang
    parser = argparse.ArgumentParser(
        parents=[pre], allow_abbrev=False,
        description=tr("CMTS 5.3.1 x64 | Close the game. By default, back up and patch game.exe.",
                       "CMTS 5.3.1 x64 | Закройте игру. По умолчанию создаётся резервная копия и изменяется game.exe."))
    edition = bundled_edition()
    title = f"CMTS-enhanced {VERSION}" + ("" if edition == "auto" else " " + edition.upper())
    parser.add_argument("--version", action="version", version=title)
    if edition == "auto":
        parser.add_argument("--edition", choices=("sd", "hd"), default="auto",
                            help=tr("Graphics for all/tools. HD requires the bundled atlases.",
                                    "Графика для all/tools. Для HD нужны атласы из репозитория."))
    parser.add_argument("file", nargs="?", help=tr("EXE or directory. Default",
                                                    "EXE или папка. По умолчанию") + f" — {DEFAULT_GAME_DIR}")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--patch", choices=game.MODES,
                        help=tr("Omit to open the menu", "Без этого параметра откроется меню"))
    action.add_argument("--status", action="store_true",
                        help=tr("Identify the given EXE only", "Проверить указанный EXE без изменений"))
    action.add_argument("--restore", action="store_true",
                        help=tr("Restore the in-place backup", "Восстановить файл из резервной копии"))
    destination = parser.add_mutually_exclusive_group()
    destination.add_argument("-o", "--output", type=Path,
                             help=tr("Write a separate EXE and keep the input unchanged",
                                     "Записать отдельный EXE и сохранить входной файл без изменений"))
    destination.add_argument("--in-place", action="store_true",
                             help=tr("Back up and patch the input EXE (default)",
                                     "Создать резервную копию и изменить входной EXE (по умолчанию)"))
    args = parser.parse_args(argv)
    edition = getattr(args, "edition", edition)
    if (args.status or args.restore) and (args.in_place or args.output):
        parser.error(tr("Do not specify a destination with --status or --restore",
                        "Не задавайте выходной файл для --status или --restore"))
    try:
        choice = "restore" if args.restore else args.patch
        if choice is None and not args.status:
            print(f"{title} | Crypto Miner Tycoon Simulator 5.3.1 x64")
            print(tr("Close the game before continuing.", "Закройте игру перед продолжением."))
        path = get_path(args.file)
        if args.status:
            data = read_known(path)
            print(path, f"({label(game.identify(data))})")
            print("SHA-256", hashlib.sha256(data).hexdigest())
            return 0
        if choice is None:
            print(path, f"({label(game.identify(read_known(path)))})")
            if args.output is None:
                print(tr("The selected EXE will be patched in place.",
                         "Исправления будут внесены в выбранный EXE."))
                print(tr("Backup", "Резервная копия"), backup_for(path))
            else:
                prior = read_known(args.output, optional=True)
                state = label(game.identify(prior)) if prior else tr("new file", "новый файл")
                print(tr("Separate copy", "Отдельная копия"), args.output, f"({state})")
            print(tr("Applying a patch keeps existing fixes.",
                     "При установке уже применённые исправления сохранятся."))
            choice = menu(can_restore=args.output is None and backup_for(path).is_file(), edition=edition)
        if choice == "restore":
            restore(path)
        elif choice:
            apply(path, choice, output=args.output, edition=edition)
        return 0
    except (PatchError, ValueError, OSError) as exc:
        print(tr("Error", "Ошибка"), exc, file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print(tr("Cancelled", "Отменено"), file=sys.stderr)
        return 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty():
            stream.reconfigure(encoding="utf-8")
    result = main()
    # Keep the result visible on double-click and drag-and-drop. Scripted
    # commands and redirected input never wait for an extra keystroke.
    if (getattr(sys, "frozen", False) and sys.stdin.isatty()
            and not any(arg.startswith("-") for arg in sys.argv[1:])):
        try:
            input(tr("Press Enter to close.", "Нажмите Enter, чтобы закрыть окно."))
        except (EOFError, KeyboardInterrupt):
            pass
    sys.exit(result)
