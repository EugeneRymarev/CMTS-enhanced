"""Install missing HD atlases without writing to the game's original graphics."""
import hashlib
import os
from pathlib import Path
import shutil
import stat
import tempfile


ATLAS = {
    'build.png': 'b7f019e530dc6b674ec36a218babe2855001fe9e7802e7e4c5d72a2323197495',
    'pack.png': '02fcb96d1a1c8e420e55723b7343cb7d1529bbb8d596b4cf5dd97b1ab4931a68',
    'people.png': '23b7c717b8fe06a3a688569c5cc3e7bdf7569b1f35e12aec2dbbe36920871038',
}
BUNDLE = Path(__file__).resolve().parents[1] / 'gfx' / 'hd4x'


def digest(path):
    sha = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            sha.update(block)
    return sha.hexdigest()


def plain(path, directory=False):
    info = path.lstat()
    valid = stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode)
    if not valid or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f'Unsupported HD texture path — {path}')


def install(root):
    """Return any custom atlases retained. Publish files atomically without clobbering."""
    directory = root
    for part in ('gfx', 'hd4x'):
        directory = directory / part
        directory.mkdir(exist_ok=True)
        plain(directory, directory=True)
    custom = []
    for name, expected in ATLAS.items():
        path = directory / name
        try:
            plain(path)
        except FileNotFoundError:
            pass
        else:
            if digest(path) != expected:
                custom.append(path)
            continue
        with tempfile.NamedTemporaryFile(dir=directory, prefix='.cmts-', delete=False) as stream:
            staged = Path(stream.name)
            try:
                with (BUNDLE / name).open('rb') as source:
                    shutil.copyfileobj(source, stream, 1024 * 1024)
                stream.flush()
                os.fsync(stream.fileno())
            except BaseException:
                stream.close()
                staged.unlink(missing_ok=True)
                raise
        try:
            if digest(staged) != expected:
                raise ValueError(f'HD texture checksum mismatch — {name}')
            if os.name == 'nt':
                os.rename(staged, path)
            else:
                os.link(staged, path)
        finally:
            staged.unlink(missing_ok=True)
    return custom
