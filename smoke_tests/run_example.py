"""Runs one lesson script the way `python script.py` would, minus the network.

Usage: python run_example.py <script.py>
Polling is replaced by a no-op, the HTTP layer by a stub and the token check is
skipped (lesson scripts keep the "BOT TOKEN HERE" placeholder). Exit code 0 means
the script ran to the point where it would start polling.
"""
import os
import runpy
import sys
import warnings
from pathlib import Path

script = Path(sys.argv[1]).resolve()

# Lesson scripts read these names; none of them is a real secret.
for name in ('BOT_TOKEN', 'TOKEN'):
    os.environ.setdefault(name, '123456789:' + 'A' * 35)
os.environ.setdefault('LOG_LEVEL', 'INFO')
os.environ.setdefault('LOG_FORMAT', '%(message)s')

import aiogram.client.bot  # noqa: E402
from aiogram import Dispatcher  # noqa: E402
from aiogram.client.session.aiohttp import AiohttpSession  # noqa: E402


async def no_network(*args, **kwargs):
    return None


aiogram.client.bot.validate_token = lambda token: True
Dispatcher.start_polling = no_network
Dispatcher.run_polling = lambda *args, **kwargs: None
AiohttpSession.make_request = no_network

# A SyntaxWarning (invalid escape sequence) is an error here: it becomes a
# SyntaxError in a future Python.
warnings.simplefilter('error', SyntaxWarning)

os.chdir(script.parent)
sys.path.insert(0, str(script.parent))
runpy.run_path(str(script), run_name='__main__')
