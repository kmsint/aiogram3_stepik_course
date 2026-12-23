# aiogram3_stepik_course

Код к курсу [«Телеграм-боты на Python и AIOgram. Введение в профессию» на Stepik](https://stepik.org/120924) (вводный курс по `aiogram` 3). Каждая папка относится к одному из разделов курса; в самих уроках на неё есть ссылка или она упоминается в тексте.

Проверено на Python 3.12 и 3.13 с `aiogram` 3.34. Если вы клонировали репозиторий раньше, а теперь хотите вернуться к прежнему состоянию, это тег `pre-2026-update` (`git checkout pre-2026-update`).

## Что в папках

| Папка | Что внутри | Раздел курса |
|---|---|---|
| `polling` | запрос обновлений напрямую через Bot API, без `aiogram` | 7. Telegram Bot API |
| `echo_bot` | первые эхо-боты | 8. Первые телеграм-боты |
| `guess_the_number_bot` | бот «Угадай число» (для одного и для многих пользователей) | 8. Первые телеграм-боты |
| `logging_examples` | настройка логирования: код, словарь, YAML | 9. Структура проекта |
| `modular_echo_bot` | эхо-бот, разбитый на модули с роутерами | 9. Структура проекта |
| `bot_template_simple` | простой шаблон проекта: конфиг, лексикон, клавиатуры, роутеры, точка входа | 9. Структура проекта |
| `arguments_passing` | передача данных между модулями | 9. Структура проекта |
| `reply_buttons`, `inline_buttons`, `callback_data_factory.py`, `menu_button`, `message_editing` | кнопки, `CallbackData`, кнопка Menu, редактирование сообщений | 10. Взаимодействие с ботом |
| `rock_paper_scissors_bot`, `book_bot` | боты «Камень, ножницы, бумага» и «Книга» с пагинацией | 10. Взаимодействие с ботом |
| `middleware_example` | миддлвари | 10. Взаимодействие с ботом |
| `formatting` | HTML, MarkdownV2, экранирование | 11. Работа с сообщениями |
| `fsm` | анкета на машине состояний (в памяти и в Redis) | 12. Машина состояний |
| `bot_for_server` | бот-анкета, которого переносят на сервер (его копия лежит в репозитории [FSM_example_bot](https://github.com/kmsint/FSM_example_bot)) | 13. Деплой и автодеплой |
| `db_echo_bot` | эхо-бот с PostgreSQL, Redis и админскими командами (нужен Docker) | 15. База данных |

Папки, которые в курсе не используются:

- `API` и `apscheduler_experiments` — черновые эксперименты автора (запросы к внешнему API и планировщик), не проверялись и могут не работать.
- `shop_bot` и `text_quest_bot` — **недописанные** боты. Они не запускаются на актуальном `aiogram` (устаревшие вызовы `Bot(parse_mode=...)` и фильтр `Text`, у `shop_bot` ещё и оборванная функция в `database/db_functions.py`). Оставлены как есть, на них не опирается ни один урок.

## Как запустить бота

Нужен Python 3.12 или новее и токен бота от [@BotFather](https://t.me/BotFather).

```bash
git clone https://github.com/kmsint/aiogram3_stepik_course.git
cd aiogram3_stepik_course
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt  # для db_echo_bot и bot_template_simple свои requirements.txt в их папках
```

- Одиночные скрипты (`echo_bot`, `formatting`, `fsm` и т. п.): вставьте токен вместо `BOT TOKEN HERE` или задайте переменную окружения `BOT_TOKEN`, затем `python3 <папка>/<файл>.py`.
- Боты из нескольких модулей (`bot_template_simple`, `modular_echo_bot`, `bot_for_server`, `rock_paper_scissors_bot`, `book_bot`, `middleware_example`): зайдите в папку, скопируйте `.env.example` в `.env`, впишите токен и запустите `python3 main.py` (в `bot_for_server` файл называется `bot.py`).
- `db_echo_bot`: порядок запуска (Docker Compose, `.env`, миграции) описан в `db_echo_bot/README.md`.

Файлы `.env` в репозиторий не попадают, в нём лежат только образцы `.env.example` с неработающими значениями.

## Проверки

Каталог `smoke_tests` содержит тесты, которые работают без сети, без токена и без Postgres/Redis: каждый одиночный скрипт запускается до места, где начался бы поллинг, а `bot_template_simple`, `modular_echo_bot`, `bot_for_server` и `db_echo_bot` собираются и получают поддельные апдейты. GitHub Actions гоняет их на Python 3.12 и 3.13.

```bash
pip install -r requirements.txt -r db_echo_bot/requirements.txt -r bot_template_simple/requirements.txt pytest
python3 -m pytest smoke_tests
```

## Interactive demos

`demos/<slug>/index.html` are self-contained interactive demos embedded in the Stepik course. GitHub Pages serves them at https://kmsint.github.io/aiogram3_stepik_course/demos/<slug>/.
