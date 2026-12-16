"""Run pytest through this PC's shared queue, so sessions do not all test at once.

Use it in place of `python -m pytest`, from the repo or worktree, with the repo's own Python:
    <venv python> test_run.py tests/structure/test_x.py -q
    python test_run.py --list        who is testing now
TEST_SLOTS sets how many runs may go at the same time (default 2).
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


def wait_for_slot(slots, what, pause=5):
    told = False
    while True:
        for n in range(1, slots + 1):
            f = take(FOLDER / f'slot{n}.txt')
            if f:
                f.truncate(0)
                f.write(what)
                f.flush()
                return n, f
        if not told:
            print('[test queue] waiting for a free slot. Testing now:', *running(slots), sep='\n  ', flush=True)
            told = True
        time.sleep(pause)


def main():
    slots = int(os.environ.get('TEST_SLOTS', 2))
    FOLDER.mkdir(exist_ok=True)
    if sys.argv[1:] == ['--list']:
        print('\n'.join(running(slots)) or 'No test run in the queue.')
        return
    what = json.dumps({
        'pid': os.getpid(), 'since': int(time.time() * 1000), 'at': time.strftime('%H:%M'), 'cwd': os.getcwd(),
        'what': ' '.join(sys.argv[1:])[:600], 'sessionId': os.environ.get('CLAUDE_CODE_SESSION_ID'),
    })
    n, held = wait_for_slot(slots, what)  # `held` stays open until this process ends
    # One run per slot, so a database named after the slot never meets another run's.
    os.environ.setdefault('PYTEST_DB_SUFFIX', f'_slot{n}')
    print(f'[test queue] slot {n}', flush=True)
    sys.path[0] = os.getcwd()  # as `python -m pytest` does
    runpy.run_module('pytest', run_name='__main__', alter_sys=True)


if __name__ == '__main__':
    main()
