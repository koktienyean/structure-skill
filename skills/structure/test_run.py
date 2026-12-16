"""Run pytest through this PC's shared queue, so sessions do not all test at once.

Use it in place of `python -m pytest`, from the repo or worktree, with the repo's own Python:
    <venv python> test_run.py tests/structure/test_x.py -q
    python test_run.py --list        who is testing now
Runs go in the order they asked. TEST_SLOTS sets how many go at the same time (default 2).
Long runs (browser tests, test_web_pages*, whole folders) go one at a time, in the last slot, so the
narrow ones always have another.
"""
import json
import os
import runpy
import sys
import tempfile
import time
from pathlib import Path

if os.name == 'nt':
    import msvcrt
else:
    import fcntl

FOLDER = Path(tempfile.gettempdir()) / 'claude-test-slots'
LOCK_AT = 1 << 20  # past the text, so others can still read who holds the slot


def take(path):
    """The open, locked file, or None when another run holds it. Windows frees it if the run dies."""
    f = open(path, 'a+', encoding='utf-8')
    try:
        if os.name == 'nt':
            f.seek(LOCK_AT)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    return f


def is_long(args):
    paths = [a.split('::')[0] for a in args if not a.startswith('-') and os.path.exists(a.split('::')[0])]
    return not paths or any(os.path.isdir(p) or 'test_web_pages' in p or 'browser' in p for p in paths)


def ask(pool):
    """My place in the pool's line: a locked file, named by the time I asked."""
    while True:
        path = FOLDER / f'wait-{pool}-{time.time_ns()}-{os.getpid()}.txt'
        f = take(path)
        if f:
            return path, f


def someone_before(path, pool):
    """Whether a live run of that pool asked before me."""
    mine = path.name.split('-')[2]
    for other in sorted(FOLDER.glob(f'wait-{pool}-*.txt')):
        if other.name.split('-')[2] >= mine:
            return False
        try:
            f = take(other)
            if not f:
                return True
            f.close()  # that run died while it waited
            other.unlink()
        except OSError:
            pass  # gone by itself
    return False


def running(slots):
    lines = []
    for n in range(1, slots + 1):
        path = FOLDER / f'slot{n}.txt'
        f = take(path)
        if f:
            f.close()
        else:
            lines.append(f'slot {n}: {path.read_text(encoding="utf-8")}')
    return lines


def wait_for_slot(slots, pool, what, pause=2):
    told = False
    path, place = ask(pool)
    while True:
        for n in () if someone_before(path, pool) else slots:
            if n == slots[-1] > 1 and pool == 'narrow' and someone_before(path, 'long'):
                continue  # the last slot goes to the long run that asked first
            f = take(FOLDER / f'slot{n}.txt')
            if f:
                f.truncate(0)
                f.write(what())
                f.flush()
                place.close()
                path.unlink(missing_ok=True)
                return n, f
        if not told:
            print('[test queue] waiting for a free slot. Testing now:', *running(max(slots)), sep='\n  ', flush=True)
            told = True
        time.sleep(pause)


def main():
    slots = int(os.environ.get('TEST_SLOTS', 2))
    FOLDER.mkdir(exist_ok=True)
    if sys.argv[1:] == ['--list']:
        print('\n'.join(running(slots)) or 'No test run in the queue.')
        return
    asked = time.time()
    pool, its_slots = ('long', [slots]) if is_long(sys.argv[1:]) else ('narrow', range(1, slots + 1))
    n, held = wait_for_slot(its_slots, pool, lambda: json.dumps({
        'pid': os.getpid(), 'since': int(time.time() * 1000), 'at': time.strftime('%H:%M'), 'cwd': os.getcwd(),
        'what': ' '.join(sys.argv[1:])[:600], 'sessionId': os.environ.get('CLAUDE_CODE_SESSION_ID'),
    }))  # `held` stays open until this process ends
    # One run per slot, so a database named after the slot never meets another run's.
    os.environ.setdefault('PYTEST_DB_SUFFIX', f'_slot{n}')
    print(f'[test queue] slot {n}, waited {time.time() - asked:.0f} s', flush=True)
    sys.path[0] = os.getcwd()  # as `python -m pytest` does
    try:
        runpy.run_module('pytest', run_name='__main__', alter_sys=True)
    except SystemExit as end:
        # Straight out: a library slow to close (.NET: 25 s) would keep the slot for nothing.
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(end.code if isinstance(end.code, int) else int(bool(end.code)))


if __name__ == '__main__':
    main()
