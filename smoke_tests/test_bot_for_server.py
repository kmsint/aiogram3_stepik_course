"""bot_for_server: the FSM questionnaire bot that the course moves to a server."""
import asyncio

import pytest
from aiogram import Bot

from conftest import (FAKE_TOKEN, command, message, photo, press, text)


@pytest.fixture
def module(monkeypatch, bot_folder):
    bot_folder('bot_for_server')
    monkeypatch.setenv('BOT_TOKEN', FAKE_TOKEN)
    import bot
    return bot


def feed(module, *updates):
    async def run():
        async with Bot(token=FAKE_TOKEN) as bot:
            for update in updates:
                await module.dp.feed_update(bot, update)
    asyncio.run(run())


def test_start_and_unknown_text(module, api):
    feed(module, command(1, '/start'), text(2, 'hello'))
    assert 'FSM' in api.texts()[0]
    assert api.texts()[1] == 'Извините, моя твоя не понимать'


def test_age_filter_survives_non_text_message(module, api):
    feed(module, command(1, '/fillform'), text(2, 'Ivan'),
         photo(3), text(4, '3'), text(5, '121'), text(6, 'abc'))
    assert api.texts()[0] == 'Пожалуйста, введите ваше имя'
    assert all(t.startswith('Возраст должен быть') for t in api.texts()[2:])
    assert len(api.texts()) == 6


def test_full_form_then_showdata(module, api):
    feed(module, command(1, '/fillform'), text(2, 'Ivan'), text(3, '120'),
         press(4, 'male'), photo(5), press(6, 'higher'), press(7, 'yes_news'),
         command(8, '/showdata'))
    assert module.user_dict[1]['name'] == 'Ivan'
    last = api.calls[-1]
    assert type(last).__name__ == 'SendPhoto'
    assert 'Возраст: 120' in last.caption
