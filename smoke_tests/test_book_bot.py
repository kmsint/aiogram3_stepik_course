"""book_bot and rock_paper_scissors_bot: edge-input fixes of lessons 11.2, 11.5."""
import asyncio

import pytest
from aiogram import Bot, Dispatcher
from aiogram.types import BotFullInfo

from conftest import FAKE_TOKEN, command, press, text


def run_updates(bot_folder, updates):
    """Feeds updates to the routers of book_bot, returns its lexicon and db."""
    bot_folder('book_bot')
    from database.database import init_db
    from handlers import other, user
    import lexicon.lexicon as lexicon

    db = init_db()
    dp = Dispatcher()
    dp.workflow_data.update(book={1: 'page 1', 2: 'page 2'}, db=db)
    dp.include_router(user.user_router)
    dp.include_router(other.other_router)

    async def run():
        async with Bot(token=FAKE_TOKEN) as bot:
            # Command('help') in a "/help@bot" message asks the bot for its
            # username; set the cache so that no network call is needed.
            bot._me = BotFullInfo.model_construct(
                id=999, is_bot=True, first_name='bot', username='testbot')
            for update in updates:
                await dp.feed_update(bot, update)
    asyncio.run(run())
    return lexicon.LEXICON, db


def test_start_with_deep_link_payload(bot_folder, api):
    lexicon, _ = run_updates(bot_folder, [command(1, '/start payload')])
    assert api.texts() == [lexicon['/start']]


def test_help_addressed_to_the_bot(bot_folder, api):
    lexicon, _ = run_updates(bot_folder, [command(1, '/help@testbot')])
    assert api.texts() == [lexicon['/help']]


def test_bookmarks_list_in_a_chat_with_a_mention(bot_folder, api):
    lexicon, _ = run_updates(bot_folder, [
        command(1, '/start'), command(2, '/continue'), press(3, '1/2'),
        command(4, '/bookmarks@testbot')])
    assert api.texts()[-1] == lexicon['/bookmarks']


def test_deleting_a_bookmark_twice(bot_folder, api):
    # The second press comes from an old copy of the edit keyboard.
    lexicon, db = run_updates(bot_folder, [
        command(1, '/start'), command(2, '/continue'), press(3, '1/2'),
        press(4, '1del'), press(5, '1del')])
    assert db['users'][1]['bookmarks'] == set()
    assert api.names().count('AnswerCallbackQuery') == 3
    edits = [c.text for c in api.calls if type(c).__name__ == 'EditMessageText']
    assert edits[-1] == lexicon['no_bookmarks']


def test_echo_of_a_non_text_message(bot_folder, api):
    from conftest import photo
    run_updates(bot_folder, [photo(1)])
    assert api.names() == ['SendMessage']
    assert 'None' not in api.texts()[0]
    assert api.texts()[0].startswith('Это эхо!')


def test_echo_of_text(bot_folder, api):
    run_updates(bot_folder, [text(1, 'hello')])
    assert api.texts() == ['Это эхо! hello']


def test_rps_normalize_raises_on_unknown_text(bot_folder):
    bot_folder('rock_paper_scissors_bot')
    from lexicon.lexicon import LEXICON_RU
    from services.services import _normalize_user_answer, get_winner

    assert _normalize_user_answer(LEXICON_RU['paper']) == 'paper'
    with pytest.raises(ValueError):
        _normalize_user_answer('не из словаря')
    with pytest.raises(ValueError):
        get_winner('не из словаря', 'rock')
    assert get_winner(LEXICON_RU['rock'], 'scissors') == 'user_won'
