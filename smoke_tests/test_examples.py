"""Every single-file lesson script starts without errors on current aiogram."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
RUNNER = Path(__file__).with_name('run_example.py')

# Folders whose scripts are standalone bots. Left out: db_echo_bot, book_bot,
# modular_echo_bot, rock_paper_scissors_bot, arguments_passing,
# middleware_example (multi-module projects, some covered by their own test),
# polling, API and apscheduler_experiments (talk to the network), shop_bot and
# text_quest_bot (unfinished).
FOLDERS = ['echo_bot', 'formatting', 'reply_buttons', 'inline_buttons', 'fsm',
           'message_editing', 'menu_button', 'callback_data_factory.py',
           'guess_the_number_bot']
SCRIPTS = sorted(p.relative_to(ROOT).as_posix()
                 for folder in FOLDERS for p in (ROOT / folder).glob('*.py'))


def start(script: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, '-I', str(RUNNER), str(ROOT / script)],
        capture_output=True, text=True, timeout=300)


@pytest.fixture(scope='module')
def results(request) -> dict:
    # One process per script (they share module names like `config`); the
    # processes of the selected tests run in parallel because each one spends
    # seconds importing aiogram.
    selected = sorted({item.callspec.params['script']
                       for item in request.session.items
                       if item.module is request.module
                       and hasattr(item, 'callspec')
                       and 'script' in item.callspec.params})
    with ThreadPoolExecutor(max_workers=8) as pool:
        return dict(zip(selected, pool.map(start, selected)))


def test_script_list_is_not_empty():
    assert len(SCRIPTS) > 30


@pytest.mark.parametrize('script', SCRIPTS)
def test_script_starts(script, results):
    assert results[script].returncode == 0, results[script].stderr[-1500:]
