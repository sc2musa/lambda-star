from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re


def require(value, message):
    if not value:
        raise ValueError(message)


def now():
    return datetime.now(timezone.utc).isoformat()


def read(path):
    # utf-8-sig: Windows PowerShell's Set-Content/Out-File write JSON with a BOM.
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def write(path, value, *, replace=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    if replace:
        temporary = path.with_name(path.name + '.tmp')
        temporary.write_text(data, encoding='utf-8', newline='\n')
        temporary.replace(path)
    else:
        with path.open('x', encoding='utf-8', newline='\n') as stream:
            stream.write(data)


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def inventory(root):
    result = {}
    root = Path(root)
    require(root.is_dir() and not root.is_symlink(), 'Expected a real directory')
    for path in sorted(root.rglob('*')):
        require(not path.is_symlink(), 'Symlinks are not allowed')
        if path.is_file():
            result[path.relative_to(root).as_posix()] = sha(path)
    return result


def inside(root, relative):
    require(isinstance(relative, str) and '\\' not in relative and ':' not in relative,
            'Expected a portable relative path')
    parts = PurePosixPath(relative)
    require(not parts.is_absolute() and bool(parts.parts) and '..' not in parts.parts,
            'Path escapes evidence root')
    root = Path(root).resolve()
    path = root.joinpath(*parts.parts)
    require(path.resolve().is_relative_to(root), 'Path escapes evidence root')
    for parent in (path, *path.parents):
        if parent == root:
            break
        require(not parent.is_symlink(), 'Symlink in evidence path')
    return path


def name(value):
    require(isinstance(value, str)
            and re.fullmatch(r'[A-Za-z0-9\u4e00-\u9fff][A-Za-z0-9_\-\u4e00-\u9fff]{0,79}', value),
            'Use a descriptive name with Chinese characters, letters, digits, underscores or hyphens')
    return value


@contextmanager
def locked(root):
    """OS locks release on crashes; no persistent stale-lock approvals are needed."""
    path = Path(root) / '.v3.lock'
    with path.open('a+b') as stream:
        stream.seek(0, os.SEEK_END)
        if stream.tell() == 0:
            stream.write(b'0')
            stream.flush()
        stream.seek(0)
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            stream.seek(0)
            if os.name == 'nt':
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream, fcntl.LOCK_UN)
