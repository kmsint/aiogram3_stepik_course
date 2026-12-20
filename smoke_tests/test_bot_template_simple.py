"""bot_template_simple: run the real main() with polling replaced by fake updates."""
import asyncio

from aiogram import Dispatcher

from conftest import FAKE_TOKEN, command, message, text

ENV = {'BOT_TOKEN': FAKE_TOKEN, 'LOG_LEVEL': 'INFO', 'LOG_FORMAT': '%(message)s'}


def run_main(monkeypatch, bot_folder, updates):
    bot_folder('bot_template_simple')
    for key, value in ENV.items():
        monkeypatch.setenv(key, value)
    import main

    async def fake_polling(self: Dispatcher, bot, **kwargs):
        for update in updates:
            await self.feed_update(bot, update)

    monkeypatch.setattr(Dispatcher, 'start_polling', fake_polling)
    asyncio.run(main.main())


def test_start_help_and_echo(monkeypatch, bot_folder, api):
    run_main(monkeypatch, bot_folder, [
        command(1, '/start'), command(2, '/help'), text(3, 'hello')])
    import lexicon.lexicon as lexicon

    # startup: menu commands, then dropping old updates, then the replies
    assert api.names() == ['SetMyCommands', 'DeleteWebhook',
                           'SendMessage', 'SendMessage', 'SendMessage']
    assert api.texts()[2:] == [lexicon.LEXICON_RU['/start'],
                               lexicon.LEXICON_RU['/help'], 'hello']
    assert [c.command for c in api.calls[0].commands] == ['/start', '/help']


def test_message_without_copyable_content_gets_a_reply(
        monkeypatch, bot_folder, api):
    run_main(monkeypatch, bot_folder, [message(1)])
    import lexicon.lexicon as lexicon
    assert api.names()[-1] == 'SendMessage'
    assert api.texts()[-1] == lexicon.LEXICON_RU['no_echo']


def test_config_is_read_through_environs(monkeypatch, bot_folder):
    bot_folder('bot_template_simple')
    for key, value in ENV.items():
        monkeypatch.setenv(key, value)
    from config.config import load_config
    config = load_config()
    assert config.bot.token == FAKE_TOKEN
    assert config.log.level == 'INFO'
