"""Offline smoke-test helpers: no network, no real token, no Postgres/Redis.

Every bot of the repo lives in its own folder and has modules with the same
top-level names (config, handlers, lexicon, ...), so `bot_folder` puts one
folder on sys.path for a test and wipes those modules afterwards.
"""
import datetime
import sys
from pathlib import Path

import pytest
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.methods import (CopyMessage, DeleteMessage, EditMessageText,
                             SendPhoto)
from aiogram.types import (CallbackQuery, Chat, Message, MessageId, PhotoSize,
                           Update, User)

ROOT = Path(__file__).resolve().parent.parent

# Has the shape of a real token (digits, colon, 35 symbols) but does not work.
FAKE_TOKEN = '123456789:' + 'A' * 35

# Top-level names that several bots of the repo define on their own.
SHARED_NAMES = {'app', 'bot', 'config', 'config_data', 'filters', 'handlers',
                'keyboards', 'lexicon', 'locales', 'main', 'middlewares',
                'services', 'states'}

USER = User(id=1, is_bot=False, first_name='Test')
CHAT = Chat(id=1, type='private')
BOT_USER = User(id=999, is_bot=True, first_name='bot')


class Api:
    """Records every Bot API call that would have gone to Telegram."""

    def __init__(self) -> None:
        self.calls: list = []

    def names(self) -> list[str]:
        return [type(call).__name__ for call in self.calls]

    def texts(self) -> list[str]:
        return [getattr(c, 'text', None) or getattr(c, 'caption', None) or ''
                for c in self.calls]


def now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


@pytest.fixture
def api(monkeypatch) -> Api:
    """Replaces the HTTP layer of every Bot with a recorder."""
    recorder = Api()

    async def make_request(self, bot, method, timeout=None):
        recorder.calls.append(method)
        if isinstance(method, DeleteMessage):
            return True
        if isinstance(method, CopyMessage):
            return MessageId(message_id=len(recorder.calls))
        if type(method).__name__.startswith(('Send', 'Edit')):
            chat_id = getattr(method, 'chat_id', 1)
            return Message(
                message_id=len(recorder.calls), date=now(),
                chat=Chat(id=chat_id if isinstance(chat_id, int) else 1,
                          type='private'),
                from_user=BOT_USER, text=getattr(method, 'text', None))
        return True

    monkeypatch.setattr(AiohttpSession, 'make_request', make_request)
    return recorder


def shared_modules() -> dict:
    return {n: m for n, m in sys.modules.items()
            if n.split('.')[0] in SHARED_NAMES}


def wipe_shared_modules() -> None:
    for name in shared_modules():
        del sys.modules[name]


@pytest.fixture
def bot_folder(monkeypatch):
    """Returns a function that makes one bot folder importable for this test."""
    saved_path = list(sys.path)
    saved = shared_modules()

    def use(name: str) -> Path:
        wipe_shared_modules()
        folder = ROOT / name
        monkeypatch.syspath_prepend(str(folder))
        return folder

    yield use
    wipe_shared_modules()
    sys.modules.update(saved)
    sys.path[:] = saved_path


def message(update_id: int, **fields) -> Update:
    return Update(update_id=update_id, message=Message(
        message_id=update_id, date=now(), chat=CHAT, from_user=USER, **fields))


def text(update_id: int, value: str) -> Update:
    return message(update_id, text=value)


def command(update_id: int, value: str) -> Update:
    entity = {'type': 'bot_command', 'offset': 0,
              'length': len(value.split()[0])}
    return message(update_id, text=value, entities=[entity])


def photo(update_id: int) -> Update:
    return message(update_id, photo=[
        PhotoSize(file_id='f', file_unique_id='u', width=1, height=1)])


def press(update_id: int, data: str) -> Update:
    origin = Message(message_id=500 + update_id, date=now(), chat=CHAT,
                     from_user=BOT_USER, text='buttons')
    return Update(update_id=update_id, callback_query=CallbackQuery(
        id=str(update_id), from_user=USER, chat_instance='x',
        message=origin, data=data))
