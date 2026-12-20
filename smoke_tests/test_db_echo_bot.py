"""db_echo_bot needs Postgres and Redis to run, so only what works offline is
checked: the config, all modules import, the routers and middlewares assemble."""
import asyncio

import pytest
from aiogram import Dispatcher

from conftest import FAKE_TOKEN

ENV = {
    'LOG_LEVEL': 'INFO', 'LOG_FORMAT': '%(message)s',
    'BOT_TOKEN': FAKE_TOKEN, 'ADMIN_IDS': '1,2',
    'POSTGRES_DB': 'db', 'POSTGRES_HOST': 'localhost', 'POSTGRES_PORT': '5432',
    'POSTGRES_USER': 'user', 'POSTGRES_PASSWORD': 'password',
    'REDIS_DATABASE': '0', 'REDIS_HOST': 'localhost', 'REDIS_PORT': '6379',
    'REDIS_USERNAME': 'default', 'REDIS_PASSWORD': 'password',
}


@pytest.fixture
def folder(monkeypatch, bot_folder):
    bot_folder('db_echo_bot')
    for key, value in ENV.items():
        monkeypatch.setenv(key, value)


def test_config_is_read_through_environs(folder):
    from config.config import load_config
    config = load_config()
    assert config.bot.token == FAKE_TOKEN
    assert config.bot.admin_ids == [1, 2]
    assert config.db.port == 5432
    assert config.redis.host == 'localhost'


def test_routers_middlewares_and_translations_assemble(folder):
    from app.bot import main as main_function  # noqa: F401 (imports everything)
    from app.bot.handlers.admin import admin_router
    from app.bot.handlers.others import others_router
    from app.bot.handlers.settings import settings_router
    from app.bot.handlers.user import user_router
    from app.bot.i18n.translator import get_translations
    from app.bot.middlewares.database import DataBaseMiddleware
    from app.bot.middlewares.i18n import TranslatorMiddleware
    from app.bot.middlewares.lang_settings import LangSettingsMiddleware
    from app.bot.middlewares.shadow_ban import ShadowBanMiddleware
    from app.bot.middlewares.statistics import ActivityCounterMiddleware

    dp = Dispatcher()
    dp.include_routers(settings_router, admin_router, user_router,
                       others_router)
    for middleware in (DataBaseMiddleware, ShadowBanMiddleware,
                       ActivityCounterMiddleware, LangSettingsMiddleware,
                       TranslatorMiddleware):
        dp.update.middleware(middleware())

    assert {'en', 'ru'} <= set(get_translations())


def test_package_supports_star_import(folder):
    # `__all__` must hold names (strings): a function object in it makes
    # `from app.bot import *` raise TypeError.
    namespace: dict = {}
    exec('from app.bot import *', namespace)
    assert callable(namespace['main'])


def test_menu_commands_follow_bot_api_format(folder):
    # Bot API: a command is 1-32 lowercase letters, digits or underscores,
    # without the leading slash (Telegram adds it in the menu itself).
    import re

    from app.bot.enums.roles import UserRole
    from app.bot.i18n.translator import get_translations
    from app.bot.keyboards.menu_button import get_main_menu_commands

    i18n = get_translations()['ru']
    for role in UserRole:
        commands = get_main_menu_commands(i18n=i18n, role=role)
        assert commands
        for command in commands:
            assert re.fullmatch(r'[a-z0-9_]{1,32}', command.command), command


@pytest.mark.parametrize('language_code, stored', [
    ('en', 'en'),
    ('de', 'ru'),   # unsupported language falls back to the default one
    (None, 'ru'),
])
def test_start_stores_only_a_supported_language(
        folder, monkeypatch, language_code, stored):
    from types import SimpleNamespace

    import app.bot.handlers.user as user_module
    from app.bot.i18n.translator import get_translations

    added = {}

    async def get_user(conn, *, user_id):
        return None

    async def add_user(conn, **kwargs):
        added.update(kwargs)

    async def noop(*args, **kwargs):
        return None

    monkeypatch.setattr(user_module, 'get_user', get_user)
    monkeypatch.setattr(user_module, 'add_user', add_user)
    translations = get_translations()
    message = SimpleNamespace(
        from_user=SimpleNamespace(id=5, username='u', language_code=language_code),
        answer=noop,
    )
    state = SimpleNamespace(get_state=noop, clear=noop)
    bot = SimpleNamespace(set_my_commands=noop)

    asyncio.run(user_module.process_start_command(
        message, conn=None, bot=bot, i18n=translations['ru'], state=state,
        admin_ids=[], translations=translations,
    ))

    assert added['language'] == stored


@pytest.mark.parametrize('handler_name', ['process_ban_command', 'process_unban_command'])
def test_ban_with_a_superscript_digit_does_not_crash(folder, handler_name):
    # '²'.isdigit() is True but int('²') raises ValueError; the handlers check
    # isdecimal(), so '²' is just an incorrect argument.
    from types import SimpleNamespace

    import app.bot.handlers.admin as admin_module

    replies = []

    async def reply(text=None, **kwargs):
        replies.append(text)

    i18n = {'incorrect_ban_arg': 'incorrect', 'incorrect_unban_arg': 'incorrect'}
    message = SimpleNamespace(reply=reply)
    command = SimpleNamespace(args='²')

    asyncio.run(getattr(admin_module, handler_name)(
        message, command=command, conn=None, i18n=i18n))

    assert replies == ['incorrect']


@pytest.mark.parametrize('rowcount, logged', [
    (1, 'User added.'),
    (0, 'User %d already exists, nothing added'),
])
def test_add_user_logs_only_a_real_insert(folder, caplog, rowcount, logged):
    import logging

    from app.bot.enums.roles import UserRole
    from app.infrastructure.database import db

    class Cursor:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *exc):
            return False

        async def execute(self, query, params=None):
            self.rowcount = rowcount

    class Conn:
        def cursor(self):
            return Cursor()

    with caplog.at_level(logging.INFO, logger=db.__name__):
        asyncio.run(db.add_user(Conn(), user_id=7, username='u', language='ru',
                                role=UserRole.USER))

    assert [r.msg[:len(logged)] for r in caplog.records] == [logged]
