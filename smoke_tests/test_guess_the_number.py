"""guess_the_number_bot: '²' passes str.isdigit() but int('²') raises
ValueError, so the number filter has to use isdecimal(), as the lesson does."""
import asyncio
import importlib.util

import pytest
from aiogram import Bot

from conftest import FAKE_TOKEN, ROOT, command, text


@pytest.mark.parametrize('script', ['guess_the_number_one_user_bot',
                                    'guess_the_number_many_users_bot'])
def test_superscript_digit_is_not_a_guess(monkeypatch, api, script):
    # The lesson script keeps the 'BOT TOKEN HERE' placeholder.
    monkeypatch.setattr('aiogram.client.bot.validate_token', lambda t: True)
    spec = importlib.util.spec_from_file_location(
        script, ROOT / 'guess_the_number_bot' / f'{script}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    async def run():
        async with Bot(token=FAKE_TOKEN) as bot:
            updates = [command(1, '/start'), text(2, 'Да'), text(3, '²')]
            for update in updates:
                await module.dp.feed_update(bot, update)
    asyncio.run(run())

    assert len(api.texts()) == 3
    assert 'числа от 1 до 100' in api.texts()[-1]
