"""One SC2 batch at a time across processes (AGENTS.md: batches never overlap).

Every runner that launches games (evaluation queue, ablation rounds) takes this slot around a batch.
A priority holder announces itself with a want file; ordinary holders wait while one exists, so
evolution rounds, whose LLM calls wait on their games, go before the next evaluation batch.
A lock or want file whose process no longer exists is removed.
"""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import time

import psutil

DEFAULT_DIR = Path(__file__).resolve().parents[2] / 'runs'


def _alive(path):
    try:
        record = json.loads(path.read_text(encoding='utf-8'))
        pid = record['pid']
    except (OSError, ValueError, KeyError, TypeError):
        return True  # being written; never steal a lock that cannot be read yet
    try:
        process = psutil.Process(pid)
        since = time.mktime(time.strptime(record['since'], '%Y-%m-%d %H:%M:%S')) if 'since' in record else None
        # After a restart the PID can belong to an unrelated, newer process.
        return since is None or process.create_time() <= since + 2
    except (psutil.Error, ValueError, OverflowError):
        return False


def _clear_stale(path):
    if path.exists() and not _alive(path):
        path.unlink(missing_ok=True)
        return True
    return False


def holder(directory=DEFAULT_DIR):
    path = Path(directory) / 'SC2_SLOT.lock'
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


@contextmanager
def sc2_slot(owner, *, priority=False, directory=DEFAULT_DIR, poll=15, log=None):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    lock = directory / 'SC2_SLOT.lock'
    record = json.dumps({'pid': os.getpid(), 'owner': owner, 'priority': priority,
                         'since': time.strftime('%Y-%m-%d %H:%M:%S')})
    want = directory / f'SC2_SLOT.want-{os.getpid()}-{abs(hash(owner)) % 10**8}'
    if priority:
        want.write_text(record, encoding='utf-8')
    announced = False
    try:
        while True:
            waiting = [p for p in directory.glob('SC2_SLOT.want-*') if p != want and not _clear_stale(p)]
            if priority or not waiting:
                try:
                    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                except FileExistsError:
                    _clear_stale(lock)
                else:
                    with os.fdopen(fd, 'w', encoding='utf-8') as out:
                        out.write(record)
                    break
            if log and not announced:
                log(f'waiting for SC2 slot (held by {holder(directory)}, {len(waiting)} priority waiters)')
                announced = True
            time.sleep(poll)
    finally:
        if priority:
            want.unlink(missing_ok=True)
    try:
        yield
    finally:
        lock.unlink(missing_ok=True)
