import json
import os
import subprocess
import sys
import time
from pathlib import Path

SCRIPT = Path(__file__).with_name('test_run.py')


def _start(tmp_path, name, body, slots='1'):
    (tmp_path / name).write_text(body, encoding='utf-8')
    env = {**os.environ, 'TEMP': str(tmp_path), 'TMP': str(tmp_path), 'TMPDIR': str(tmp_path), 'TEST_SLOTS': slots}
    env.pop('PYTEST_DB_SUFFIX', None)
    return subprocess.Popen([sys.executable, str(SCRIPT), name, '-q', '-s', '-p', 'no:cacheprovider'], cwd=tmp_path,
                            env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def _wait(path):
    end = time.time() + 60
    while not path.exists():
        assert time.time() < end, f'{path.name} never came'
        time.sleep(0.2)


def test_second_run_waits_and_a_killed_run_frees_its_slot(tmp_path):
    first = _start(tmp_path, 'test_a.py', "import time\ndef test_a():\n    open('a_on','w').close(); time.sleep(120)\n")
    _wait(tmp_path / 'a_on')
    held = json.loads((tmp_path / 'claude-test-slots' / 'slot1.txt').read_text(encoding='utf-8'))
    assert held['what'].startswith('test_a.py') and held['pid'], held
    second = _start(tmp_path, 'test_b.py', "import os\ndef test_b():\n    open('b_on','w').close()\n"
                                           "    assert os.environ['PYTEST_DB_SUFFIX'] == '_slot1'\n")
    time.sleep(6)
    assert not (tmp_path / 'b_on').exists(), 'the second run did not wait'
    first.kill()
    out, _ = second.communicate(timeout=90)
    assert second.returncode == 0, out
    assert 'waiting for a free slot' in out and 'test_a.py' in out


HOLD = ("import time, pathlib\ndef test_x():\n    open('%s_on','w').close()\n"
        "    while not pathlib.Path('go').exists(): time.sleep(0.1)\n")


def test_the_one_who_asked_first_goes_first(tmp_path):
    first = _start(tmp_path, 'test_a.py', HOLD % 'a')
    _wait(tmp_path / 'a_on')
    waiting = []
    for name in 'bcd':
        waiting.append(_start(tmp_path, f'test_{name}.py', f"def test_x():\n    open('order','a').write('{name}')\n"))
        time.sleep(1.5)
    waiting[1].kill()  # dies in the line: it must not block d
    (tmp_path / 'go').touch()
    for run in (first, waiting[0], waiting[2]):
        out, _ = run.communicate(timeout=90)
        assert run.returncode == 0, out
    waiting[1].communicate()
    assert (tmp_path / 'order').read_text() == 'bd'
    assert not list((tmp_path / 'claude-test-slots').glob('wait-*'))


def test_one_long_run_at_a_time_and_a_narrow_one_passes_it(tmp_path):
    runs = [_start(tmp_path, 'test_web_pages_a.py', HOLD % 'a', slots='2')]
    _wait(tmp_path / 'a_on')
    runs.append(_start(tmp_path, 'test_browser_b.py', "def test_x():\n    open('b_on','w').close()\n", slots='2'))
    time.sleep(1.5)
    narrow = _start(tmp_path, 'test_n.py', 'def test_x():\n    pass\n', slots='2')
    out, _ = narrow.communicate(timeout=90)
    assert narrow.returncode == 0, out
    assert not (tmp_path / 'b_on').exists(), 'two long runs at once'
    (tmp_path / 'go').touch()
    for run in runs:
        out, _ = run.communicate(timeout=90)
        assert run.returncode == 0, out


def test_a_failing_test_still_fails(tmp_path):
    run = _start(tmp_path, 'test_c.py', 'def test_c():\n    assert False\n')
    run.communicate(timeout=90)
    assert run.returncode == 1
