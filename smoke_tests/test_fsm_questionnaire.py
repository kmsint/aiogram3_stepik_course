"""fsm/fsm_questionnaire.py: the age step survives input that is not an age.

The age filter used to be a lambda over `x.text.isdigit()`: a photo or a
sticker has no text (AttributeError) and '²' passes isdigit() but fails int()
(ValueError). Either one crashed the handler instead of reaching the
"age must be a number from 4 to 120" warning.
"""
import asyncio
import importlib.util

import pytest
from aiogram import Bot

from conftest import FAKE_TOKEN, ROOT, command, photo, text

AGE_WARNING = 'Возраст должен быть целым числом от 4 до 120'
GENDER_PROMPT = 'Укажите ваш пол'


def load_bot(monkeypatch):
    # The lesson script keeps the 'BOT TOKEN HERE' placeholder; make Bot()
    # accept it, as smoke_tests/run_example.py does.
    monkeypatch.setattr('aiogram.client.bot.validate_token', lambda t: True)
    spec = importlib.util.spec_from_file_location(
        'fsm_questionnaire', ROOT / 'fsm' / 'fsm_questionnaire.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def at_age_step(monkeypatch, api, updates):
    """Feeds /fillform, a name, then `updates`; returns the texts sent."""
    module = load_bot(monkeypatch)
    dp = module.dp  # the script's own dispatcher with MemoryStorage

    async def run():
        async with Bot(token=FAKE_TOKEN) as bot:
            await dp.feed_update(bot, command(1, '/fillform'))
            await dp.feed_update(bot, text(2, 'Иван'))
            for update in updates():
                await dp.feed_update(bot, update)
    asyncio.run(run())
    return api.texts()[2:]


@pytest.mark.parametrize('value', ['²', '٣', '3', '121', '0', '-5', 'abc', '',
                                   '4.5'])
def test_wrong_text_gets_the_warning(monkeypatch, api, value):
    sent = at_age_step(monkeypatch, api, lambda: [text(3, value)])
    assert len(sent) == 1 and sent[0].startswith(AGE_WARNING)


def test_photo_gets_the_warning_without_crash(monkeypatch, api):
    sent = at_age_step(monkeypatch, api, lambda: [photo(3)])
    assert len(sent) == 1 and sent[0].startswith(AGE_WARNING)


@pytest.mark.parametrize('value', ['4', '30', '120'])
def test_correct_age_moves_to_gender(monkeypatch, api, value):
    sent = at_age_step(monkeypatch, api, lambda: [text(3, value)])
    assert len(sent) == 1 and GENDER_PROMPT in sent[0]
