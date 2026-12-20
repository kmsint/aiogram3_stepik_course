# bot_template_simple

Простой шаблон проекта телеграм-бота на `aiogram` 3 ровно в том виде, в каком он строится в разделе 9 курса [«Телеграм-боты на Python и AIOgram. Введение в профессию» на Stepik](https://stepik.org/120924) («Структура проекта», уроки про конфиг, точку входа и роутеры). Внутри эхо-бот: он отвечает на `/start` и `/help` и присылает копию любого другого сообщения.

Что где лежит:

```
bot_template_simple
 |_ .env.example        образец файла с секретами (сам .env в git не попадает)
 |_ .gitignore
 |_ main.py             точка входа: конфиг, бот, диспетчер, роутеры, запуск поллинга
 |_ requirements.txt
 |_ config/config.py    чтение .env через environs, классы Config, TgBot, LogSettings
 |_ handlers/           хэндлеры; у каждого модуля свой роутер
 |   |_ user.py         команды /start и /help
 |   |_ other.py        эхо на всё остальное
 |_ keyboards/set_menu.py  команды для кнопки Menu
 |_ lexicon/lexicon.py  тексты ответов бота и описания команд
```

## Как запустить

Нужен Python 3.12 или новее и токен бота от [@BotFather](https://t.me/BotFather).

```bash
git clone https://github.com/kmsint/aiogram3_stepik_course.git
cd aiogram3_stepik_course/bot_template_simple
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # впишите в .env токен своего бота
python3 main.py
```

## Как превратить шаблон в своего бота

- Скопируйте папку `bot_template_simple` под новым именем и сделайте из неё свой репозиторий.
- Новые тексты добавляйте в `lexicon/lexicon.py`, новые хэндлеры кладите в модули пакета `handlers` (или заведите новые, не забыв подключить их роутер в `main.py` через `dp.include_router`).
- Новые настройки (ключи API, адреса баз данных) добавляйте в `.env`, в `.env.example` (с неработающими значениями) и в `config/config.py`.

Для более сложных проектов (база данных, middleware, шаблоны сообщений на нескольких языках) смотрите продвинутый шаблон [aiogram_bot_template](https://github.com/kmsint/aiogram_bot_template) и продвинутый курс по телеграм-ботам.
