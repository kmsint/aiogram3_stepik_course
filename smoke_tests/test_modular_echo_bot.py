"""modular_echo_bot: the routers-based echo bot from the course (lesson 9.7)."""
import asyncio

from aiogram import Bot, Dispatcher

from conftest import FAKE_TOKEN, command, text


def test_routers_answer(monkeypatch, bot_folder, api):
    bot_folder('modular_echo_bot')
    from handlers import other, user
    import lexicon.lexicon as lexicon

    dp = Dispatcher()
    dp.include_router(user.router)
    dp.include_router(other.router)

    async def run():
        async with Bot(token=FAKE_TOKEN) as bot:
            for update in (command(1, '/start'), command(2, '/help'),
                           text(3, 'hello')):
                await dp.feed_update(bot, update)
    asyncio.run(run())

    assert api.names() == ['SendMessage'] * 3
    assert api.texts() == [lexicon.LEXICON_RU['/start'],
                           lexicon.LEXICON_RU['/help'], 'hello']
